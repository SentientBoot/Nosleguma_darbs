"""Publiskā MCP datu API pārbaudes atsevišķā pagaidu datubāzē."""

from datetime import timedelta
import json
from pathlib import Path
import re
import secrets
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from sqlalchemy import event
from sqlalchemy.exc import OperationalError

from app import create_app
from datubaze import Darbinieks, InstrumentaEksemplars, InstrumentaVeids, Izsniegsana, db, tagad_utc
from sakumdati import ievietot_sakumdatus


class ApiParbaudes(unittest.TestCase):
    def setUp(self):
        sakne = Path(__file__).resolve().parents[1] / "instance"
        sakne.mkdir(exist_ok=True)
        pagaidu = TemporaryDirectory(prefix="api-tests-", dir=sakne)
        self.addCleanup(pagaidu.cleanup)
        mape = Path(pagaidu.name).resolve()
        self.assertTrue(mape.is_relative_to(sakne.resolve()))
        self.app = create_app({
            "TESTING": True, "SECRET_KEY": secrets.token_urlsafe(48),
            "SQLALCHEMY_DATABASE_URI": "sqlite:///" + (mape / "tests.db").as_posix(),
            "SESSION_COOKIE_SECURE": False, "PUBLISKA_VIDE": False, "RENDER_VIDE": False,
        })
        self.addCleanup(self.aizvert_datubazi)
        self.klients = self.app.test_client()
        self.konti = []
        with self.app.app_context():
            db.create_all()
            ievietot_sakumdatus()
            for administrators in (False, True):
                parole = secrets.token_urlsafe(24)
                konts = Darbinieks(
                    lietotajvards=secrets.token_hex(12), vards="Demonstrācija " + secrets.token_hex(6),
                    ir_administrators=administrators,
                )
                konts.iestatit_paroli(parole)
                db.session.add(konts)
                db.session.flush()
                self.konti.append({
                    "id": konts.id, "lietotajvards": konts.lietotajvards,
                    "vards": konts.vards, "parole": parole, "hash": konts.paroles_jaucejvertiba,
                })
            self.eksemplari = {e.inventara_numurs: e.id for e in db.session.scalars(db.select(InstrumentaEksemplars))}
            self.veida_id = db.session.get(InstrumentaEksemplars, self.eksemplari["URB-001"]).veida_id
            laiks = tagad_utc()
            aktiva = Izsniegsana(eksemplara_id=self.eksemplari["URB-001"], darbinieka_id=self.konti[0]["id"], panemsanas_laiks=laiks)
            db.session.add_all([
                aktiva,
                Izsniegsana(eksemplara_id=self.eksemplari["URB-002"], darbinieka_id=self.konti[1]["id"], panemsanas_laiks=laiks - timedelta(hours=2), atgriesanas_laiks=laiks - timedelta(hours=1)),
            ])
            db.session.commit()
            self.izsniegsanas_id = aktiva.id
        self.meklet = "/api/instrumenti"
        self.pieejamiba = f"/api/instrumenti/{self.veida_id}/pieejamiba"
        self.lietotajs = "/api/eksemplari/URB-001/lietotajs"

    def aizvert_datubazi(self):
        with self.app.app_context():
            db.session.remove()
            db.engine.dispose()

    def csrf(self, klients):
        atbilde = klients.get("/mans-konts", follow_redirects=True)
        return re.search(r'name="csrf_token" value="([^"]+)"', atbilde.text).group(1)

    def pieteikties(self, numurs):
        klients = self.app.test_client()
        konts = self.konti[numurs]
        atbilde = klients.post("/pieteikties", data={
            "csrf_token": self.csrf(klients),
            "lietotajvards": konts["lietotajvards"], "parole": konts["parole"],
        })
        self.assertEqual(atbilde.status_code, 302)
        return klients

    def dati(self):
        with self.app.app_context():
            return {t.name: db.session.execute(db.select(t).order_by(t.c.id)).all() for t in db.metadata.sorted_tables}

    def test_meklesana_reizmanto_majaslapas_frazes_un_diakritikas_apstradi(self):
        for fraze in ("URBJMASINA URB-18", "urb-003", "urbjmašīna akumulatora"):
            atbilde = self.klients.get(self.meklet, query_string={"fraze": fraze})
            self.assertEqual(atbilde.status_code, 200)
            self.assertTrue(atbilde.json["atrasts"])
            self.assertEqual(atbilde.json["veidu_skaits"], 1)
            instruments, = atbilde.json["instrumenti"]
            self.assertEqual(instruments["id"], self.veida_id)
            self.assertEqual(instruments["pieejamiba"], {"kopa": 3, "brivi": 2, "aiznemti": 1})

    def test_rezultatu_skaits_un_limits(self):
        atbilde = self.klients.get(self.meklet).json
        self.assertEqual((atbilde["veidu_skaits"], atbilde["atgriezti"]), (6, 6))
        atbilde = self.klients.get(self.meklet, query_string={"limits": "1"}).json
        self.assertEqual((atbilde["veidu_skaits"], atbilde["atgriezti"], len(atbilde["instrumenti"])), (6, 1, 1))

    def test_tris_darbibas_saprotami_atbild_ja_nav_atrasts(self):
        adreses = (
            self.meklet + "?fraze=neeksistejoss-instruments",
            "/api/instrumenti/2147483647/pieejamiba",
            "/api/eksemplari/NEZINAMS-999/lietotajs",
        )
        for adrese in adreses:
            atbilde = self.klients.get(adrese)
            self.assertEqual(atbilde.status_code, 200)
            self.assertIs(atbilde.json["atrasts"], False)
            self.assertIn("nav atrast", atbilde.json["pazinojums"])

    def test_pieejamiba_un_pasreizejais_lietotajs(self):
        pieejamiba = self.klients.get(self.pieejamiba).json
        self.assertEqual(pieejamiba["pieejamiba"], {"kopa": 3, "brivi": 2, "aiznemti": 1})
        self.assertEqual({e["inventara_numurs"]: e["statuss"] for e in pieejamiba["eksemplari"]}, {
            "URB-001": "aiznemts", "URB-002": "pieejams", "URB-003": "pieejams",
        })
        aiznemts = self.klients.get(self.lietotajs).json
        self.assertEqual(aiznemts["darbinieks"], self.konti[0]["vards"])
        self.assertEqual(aiznemts["statuss"], "aiznemts")
        brivs = self.klients.get("/api/eksemplari/urb-002/lietotajs").json
        self.assertEqual(brivs["statuss"], "pieejams")
        self.assertIsNone(brivs["darbinieks"])

    def test_api_uzreiz_redz_majaslapa_panemsanu_un_atgriesanu(self):
        klients = self.pieteikties(0)
        for numurs in ("URB-002", "URB-003"):
            atbilde = klients.post(f"/eksemplari/{self.eksemplari[numurs]}/panemt", data={"csrf_token": self.csrf(klients)})
            self.assertEqual(atbilde.status_code, 302)
        self.assertEqual(self.klients.get(self.pieejamiba).json["pieejamiba"], {"kopa": 3, "brivi": 0, "aiznemti": 3})
        self.assertIn("Brīvi 0 no 3", klients.get(f"/instrumenti/{self.veida_id}").text)
        tukss = self.klients.get(self.meklet, query_string={"fraze": "URB-18", "tikai_brivie": "true"}).json
        self.assertFalse(tukss["atrasts"])
        self.assertEqual(klients.post(f"/izsniegsanas/{self.izsniegsanas_id}/atgriezt", data={"csrf_token": self.csrf(klients)}).status_code, 302)
        self.assertEqual(self.klients.get(self.pieejamiba).json["pieejamiba"]["brivi"], 1)
        self.assertIsNone(self.klients.get(self.lietotajs).json["darbinieks"])
        self.assertTrue(self.klients.get(self.meklet, query_string={"fraze": "URB-18", "tikai_brivie": "true"}).json["atrasts"])

    def test_api_uzreiz_redz_administratora_labojumu(self):
        klients = self.pieteikties(1)
        jauns = "Atjaunināts demonstrācijas instruments"
        self.assertEqual(klients.post(f"/parvaldiba/veidi/{self.veida_id}/labot", data={
            "csrf_token": self.csrf(klients), "nosaukums": jauns,
            "razotajs": "Paraugs", "modelis": "URB-18", "kategorija": "Urbšana", "apraksts": "Izdomāti dati.",
        }).status_code, 302)
        atbilde = self.klients.get(self.meklet, query_string={"fraze": "atjauninats"}).json
        self.assertEqual(atbilde["instrumenti"][0]["nosaukums"], jauns)
        self.assertEqual(self.klients.get(self.pieejamiba).json["instruments"]["nosaukums"], jauns)

    def test_api_neatklaj_kontu_piekluves_datus(self):
        for adrese in (self.meklet, self.pieejamiba, self.lietotajs, "/openapi.json"):
            atbilde = self.klients.get(adrese)
            teksts = json.dumps(atbilde.json, ensure_ascii=False)
            for konts in self.konti:
                for lauks in ("lietotajvards", "parole", "hash"):
                    self.assertNotIn(konts[lauks], teksts)
            self.assertNotIn(self.app.config["SECRET_KEY"], teksts)
            for lauks in ("paroles_jaucejvertiba", "darbinieka_id", "ir_administrators"):
                self.assertNotIn(lauks, teksts)

    def test_nederigi_parametri_atgriez_saprotamu_json(self):
        for parametri in (
            {"fraze": "x" * 201}, {"fraze": "x\x00"}, {"tikai_brivie": "varbut"},
            *({"limits": value} for value in ("", "0", "51", "-1", "1.5", "99999999999999999999")),
            {"sql": "SELECT"}, [("fraze", "urbis"), ("fraze", "zagis")],
        ):
            atbilde = self.klients.get(self.meklet, query_string=parametri)
            self.assertEqual(atbilde.status_code, 400)
            self.assertTrue(atbilde.json["kluda"])
        for identifikators in ("0", "-1", "abc", "2147483648", "9" * 200):
            self.assertEqual(self.klients.get(f"/api/instrumenti/{identifikators}/pieejamiba").status_code, 400)
        for numurs in ("AB", "-ABC", "A_BC", "A" * 41):
            self.assertEqual(self.klients.get(f"/api/eksemplari/{numurs}/lietotajs").status_code, 400)
        self.assertEqual(self.klients.get(self.pieejamiba + "?nezinams=1").status_code, 400)
        self.assertEqual(self.klients.get(self.lietotajs + "?nezinams=1").status_code, 400)

    def test_api_nolasisana_neveic_datubazes_izmainas(self):
        pirms = self.dati()
        komandas = []
        def ierakstit(_conn, _cursor, statement, _params, _context, _many):
            komandas.append(statement)
        with self.app.app_context():
            dzinejs = db.engine
            event.listen(dzinejs, "before_cursor_execute", ierakstit)
            try:
                for adrese in (self.meklet, self.pieejamiba, self.lietotajs, "/openapi.json"):
                    self.assertEqual(self.klients.get(adrese).status_code, 200)
            finally:
                event.remove(dzinejs, "before_cursor_execute", ierakstit)
        self.assertEqual(self.dati(), pirms)
        self.assertFalse(any(re.match(r"\s*(INSERT|UPDATE|DELETE|REPLACE|CREATE|DROP|ALTER|TRUNCATE)\b", statement, re.I) for statement in komandas))

    def test_ari_administrators_nevar_rakstit_caur_api(self):
        klients = self.pieteikties(1)
        tokens = self.csrf(klients)
        pirms = self.dati()
        for adrese in (self.meklet, self.pieejamiba, self.lietotajs, "/openapi.json"):
            for metode in ("POST", "PUT", "PATCH", "DELETE"):
                atbilde = klients.open(adrese, method=metode, headers={"X-CSRFToken": tokens}, json={"nosaukums": "Pārbaude"})
                self.assertEqual(atbilde.status_code, 405)
        self.assertEqual(self.dati(), pirms)

    def test_datubazes_kluda_neatklaj_privatas_vertibas(self):
        privats = secrets.token_urlsafe(24)
        with patch("api.meklet_instrumentu_veidus", side_effect=OperationalError(privats, {}, Exception(privats))):
            atbilde = self.klients.get(self.meklet)
        self.assertEqual(atbilde.status_code, 503)
        self.assertEqual(set(atbilde.json), {"kluda"})
        self.assertNotIn(privats, atbilde.text)

    def test_openapi_apraksta_tikai_tris_get_darbibas(self):
        atbilde = self.klients.get("/openapi.json", base_url="https://parbaude.invalid")
        spec = atbilde.json
        self.assertEqual(spec["openapi"], "3.0.3")
        self.assertEqual(spec["servers"], [{"url": "https://parbaude.invalid"}])
        self.assertEqual(len(spec["paths"]), 3)
        nosaukumi = set()
        for path, metodes in spec["paths"].items():
            self.assertEqual(set(metodes), {"get"})
            operation = metodes["get"]
            nosaukumi.add(operation["operationId"])
            self.assertIn("Lieto", operation["description"])
            for param in operation.get("parameters", []):
                if param["in"] == "path":
                    self.assertTrue(param["required"])
                    self.assertIn("{" + param["name"] + "}", path)
        self.assertEqual(nosaukumi, {"meklet_instrumentus", "instrumenta_pieejamiba", "eksemplara_lietotajs"})
        def parbaudit_atsauces(value):
            if isinstance(value, dict):
                if "$ref" in value:
                    self.assertTrue(value["$ref"].startswith("#/components/schemas/"))
                    self.assertIn(value["$ref"].split("/")[-1], spec["components"]["schemas"])
                for item in value.values():
                    parbaudit_atsauces(item)
            elif isinstance(value, list):
                for item in value:
                    parbaudit_atsauces(item)
        parbaudit_atsauces(spec)
        self.assertEqual(atbilde.headers["Cache-Control"], "no-store")


if __name__ == "__main__":
    unittest.main()
