"""Izsniegšanas pārbaudes pagaidu datubāzēs ar nejaušiem testa kontiem."""

from concurrent.futures import ThreadPoolExecutor
from datetime import timedelta
import json
from pathlib import Path
import re
import secrets
from tempfile import TemporaryDirectory
from threading import Barrier
import unittest
from urllib.parse import parse_qs, urlsplit

from sqlalchemy.exc import IntegrityError

from app import create_app
from aprite import iegut_aktivas_izsniegsanas
from datubaze import Darbinieks, InstrumentaEksemplars, Izsniegsana, db, tagad_utc
from sakumdati import ievietot_sakumdatus


class ApritesParbaudes(unittest.TestCase):
    def setUp(self):
        lokalie_dati = Path(__file__).resolve().parents[1] / "instance"
        lokalie_dati.mkdir(exist_ok=True)
        pagaidu_mape = TemporaryDirectory(prefix="aprites-tests-", dir=lokalie_dati)
        self.addCleanup(pagaidu_mape.cleanup)
        datubazes_cels = Path(pagaidu_mape.name).resolve()
        self.assertTrue(datubazes_cels.is_relative_to(lokalie_dati.resolve()))
        self.iestatijumi = {
            "TESTING": True,
            "SECRET_KEY": secrets.token_urlsafe(48),
            "SQLALCHEMY_DATABASE_URI": "sqlite:///" + (datubazes_cels / "tests.db").as_posix(),
            "SESSION_COOKIE_SECURE": False,
        }
        self.app = create_app(self.iestatijumi)
        self.addCleanup(self.aizvert_datubazi, self.app)
        self.konti = []
        with self.app.app_context():
            db.create_all()
            ievietot_sakumdatus()
            for administrators in (False, False, True):
                parole = secrets.token_urlsafe(24)
                darbinieks = Darbinieks(
                    lietotajvards=secrets.token_hex(10),
                    vards="Demonstrācija " + secrets.token_hex(6),
                    ir_administrators=administrators,
                )
                darbinieks.iestatit_paroli(parole)
                db.session.add(darbinieks)
                db.session.flush()
                self.konti.append({
                    "id": darbinieks.id,
                    "lietotajvards": darbinieks.lietotajvards,
                    "vards": darbinieks.vards,
                    "parole": parole,
                    "jaucejvertiba": darbinieks.paroles_jaucejvertiba,
                })
            db.session.commit()
            self.eksemplari = {
                eksemplars.inventara_numurs: eksemplars.id
                for eksemplars in db.session.scalars(db.select(InstrumentaEksemplars))
            }
            self.veida_id = db.session.get(InstrumentaEksemplars, self.eksemplari["URB-001"]).veida_id

    @staticmethod
    def aizvert_datubazi(app):
        with app.app_context():
            db.session.remove()
            db.engine.dispose()

    def csrf_tokens(self, atbilde):
        atrasts = re.search(r'name="csrf_token" value="([^"]+)"', atbilde.text)
        self.assertIsNotNone(atrasts)
        return atrasts.group(1)

    def pieteikties(self, konta_numurs=0, app=None):
        klients = (app or self.app).test_client()
        konts = self.konti[konta_numurs]
        tokens = self.csrf_tokens(klients.get("/pieteikties"))
        atbilde = klients.post("/pieteikties", data={
            "csrf_token": tokens,
            "lietotajvards": konts["lietotajvards"],
            "parole": konts["parole"],
        })
        self.assertEqual(atbilde.status_code, 302)
        return klients

    def sutit_formu(self, klients, adrese, **lauki):
        tokens = self.csrf_tokens(klients.get("/mans-konts"))
        return klients.post(adrese, data={"csrf_token": tokens, **lauki})

    def panemsanas_adrese(self, numurs="URB-001"):
        return f"/eksemplari/{self.eksemplari[numurs]}/panemt"

    def aktivas(self):
        with self.app.app_context():
            return [
                (izsniegsana.id, izsniegsana.eksemplara_id, izsniegsana.darbinieka_id)
                for izsniegsana in db.session.scalars(db.select(Izsniegsana).where(
                    Izsniegsana.atgriesanas_laiks.is_(None)
                ))
            ]

    def test_panemsana_un_atgriesana_atjauno_skatus(self):
        klients = self.pieteikties()
        self.assertIn("Brīvi 3 no 3", klients.get("/", query_string={"q": "URB-18"}).text)
        atbilde = self.sutit_formu(
            klients, self.panemsanas_adrese(), darbinieka_id=self.konti[1]["id"]
        )
        self.assertEqual(atbilde.status_code, 302)
        izsniegsanas_id, _, ipasnieks = self.aktivas()[0]
        self.assertEqual(ipasnieks, self.konti[0]["id"])
        self.assertIn("Brīvi 2 no 3", klients.get("/", query_string={"q": "URB-18"}).text)
        self.assertIn("URB-001", klients.get("/mani-instrumenti").text)
        self.assertIn(self.konti[0]["vards"], klients.get(f"/instrumenti/{self.veida_id}").text)
        self.assertEqual(self.sutit_formu(
            klients, f"/izsniegsanas/{izsniegsanas_id}/atgriezt"
        ).status_code, 302)
        self.assertEqual(self.aktivas(), [])
        atbilde = klients.get("/mani-instrumenti")
        self.assertEqual(atbilde.status_code, 200)
        self.assertIn("<main>", atbilde.text)
        # Paziņojums par atgriešanu drīkst saturēt numuru; pārbaudām pašu sarakstu.
        saraksts = atbilde.text.partition("<main>")[2].partition("</main>")[0]
        self.assertNotIn("URB-001", saraksts)
        self.assertIn("Brīvi 3 no 3", klients.get("/", query_string={"q": "URB-18"}).text)
        with self.app.app_context():
            vesture = db.session.get(Izsniegsana, izsniegsanas_id)
            self.assertIsNotNone(vesture.atgriesanas_laiks)
            self.assertGreaterEqual(vesture.atgriesanas_laiks, vesture.panemsanas_laiks)

    def test_atkartota_panemsana_tiek_noraidita_ari_datubaze(self):
        pirmais, otrais = self.pieteikties(0), self.pieteikties(1)
        self.sutit_formu(pirmais, self.panemsanas_adrese())
        self.assertEqual(self.sutit_formu(otrais, self.panemsanas_adrese()).status_code, 302)
        self.assertEqual(len(self.aktivas()), 1)
        self.assertEqual(self.aktivas()[0][2], self.konti[0]["id"])
        with self.app.app_context():
            db.session.add(Izsniegsana(
                eksemplara_id=self.eksemplari["URB-001"], darbinieka_id=self.konti[1]["id"]
            ))
            with self.assertRaises(IntegrityError):
                db.session.commit()
            db.session.rollback()

    def test_cits_darbinieks_un_administrators_nevar_atgriezt_svesu(self):
        ipasnieks = self.pieteikties(0)
        self.sutit_formu(ipasnieks, self.panemsanas_adrese())
        izsniegsanas_id = self.aktivas()[0][0]
        adrese = f"/izsniegsanas/{izsniegsanas_id}/atgriezt"
        for konts in (1, 2):
            cits = self.pieteikties(konts)
            self.assertNotIn(adrese, cits.get(f"/instrumenti/{self.veida_id}").text)
            self.assertEqual(self.sutit_formu(cits, adrese).status_code, 403)
        self.assertEqual(len(self.aktivas()), 1)

    def test_veca_atgriesanas_forma_neatgriez_jaunu_izsniegsanu(self):
        klients = self.pieteikties()
        self.sutit_formu(klients, self.panemsanas_adrese())
        vecais_id = self.aktivas()[0][0]
        veca_adrese = f"/izsniegsanas/{vecais_id}/atgriezt"
        self.sutit_formu(klients, veca_adrese)
        self.sutit_formu(klients, self.panemsanas_adrese())
        jaunais_id = self.aktivas()[0][0]
        self.assertNotEqual(vecais_id, jaunais_id)
        self.sutit_formu(klients, veca_adrese)
        self.assertEqual(self.aktivas()[0][0], jaunais_id)
        jauna_adrese = f"/izsniegsanas/{jaunais_id}/atgriezt"
        self.sutit_formu(klients, jauna_adrese)
        with self.app.app_context():
            pirmais_laiks = db.session.get(Izsniegsana, jaunais_id).atgriesanas_laiks
        self.sutit_formu(klients, jauna_adrese)
        with self.app.app_context():
            self.assertEqual(db.session.get(Izsniegsana, jaunais_id).atgriesanas_laiks, pirmais_laiks)
            self.assertEqual(db.session.scalar(db.select(db.func.count(Izsniegsana.id))), 2)

    def test_pieteiksanas_csrf_post_un_identifikatoru_parbaudes(self):
        viesis = self.app.test_client()
        self.assertEqual(viesis.get("/mani-instrumenti").status_code, 302)
        tokens = self.csrf_tokens(viesis.get("/pieteikties"))
        self.assertEqual(viesis.post(self.panemsanas_adrese(), data={
            "csrf_token": tokens,
        }).status_code, 302)
        klients = self.pieteikties()
        self.assertEqual(klients.post(self.panemsanas_adrese()).status_code, 400)
        self.assertEqual(klients.get(self.panemsanas_adrese()).status_code, 405)
        self.assertEqual(klients.get("/izsniegsanas/1/atgriezt").status_code, 405)
        self.assertEqual(self.aktivas(), [])
        for adrese in ("/eksemplari/0/panemt", "/eksemplari/99999/panemt",
                       "/izsniegsanas/99999/atgriezt"):
            self.assertEqual(self.sutit_formu(klients, adrese).status_code, 404)

    def test_brivo_filtrs_pazud_un_atjaunojas_pec_atgriesanas(self):
        klients = self.pieteikties()
        for numurs in ("URB-001", "URB-002", "URB-003"):
            self.sutit_formu(klients, self.panemsanas_adrese(numurs))
        self.assertIn("Brīvi 0 no 3", klients.get("/", query_string={"q": "URB-18"}).text)
        atlase = {"q": "URB-18", "tikai_brivie": "1"}
        self.assertNotRegex(klients.get("/", query_string=atlase).text, r"<article\b")
        izsniegsanas_id = self.aktivas()[0][0]
        self.sutit_formu(klients, f"/izsniegsanas/{izsniegsanas_id}/atgriezt")
        atbilde = klients.get("/", query_string=atlase)
        self.assertRegex(atbilde.text, r"<article\b")
        self.assertIn("Brīvi 1 no 3", atbilde.text)

    def test_divi_vienlaicigi_panemsanas_meginajumi(self):
        klienti = [self.pieteikties(0), self.pieteikties(1)]
        tokens = [self.csrf_tokens(klients.get("/mans-konts")) for klients in klienti]
        barjera = Barrier(2, timeout=10)

        def meginat(numurs):
            barjera.wait()
            return klienti[numurs].post(self.panemsanas_adrese(), data={
                "csrf_token": tokens[numurs],
            }).status_code

        with ThreadPoolExecutor(max_workers=2) as izpilditajs:
            rezultati = list(izpilditajs.map(meginat, (0, 1)))
        self.assertEqual(rezultati, [302, 302])
        self.assertEqual(len(self.aktivas()), 1)

    def test_dati_un_sesija_saglabajas_pec_lietotnes_atkartotas_izveides(self):
        klients = self.pieteikties()
        self.sutit_formu(klients, self.panemsanas_adrese())
        sesija = klients.get_cookie("session").value
        cita_lietotne = create_app(self.iestatijumi)
        self.addCleanup(self.aizvert_datubazi, cita_lietotne)
        cits_klients = cita_lietotne.test_client()
        cits_klients.set_cookie("session", sesija)
        atbilde = cits_klients.get("/mani-instrumenti")
        self.assertEqual(atbilde.status_code, 200)
        self.assertIn("URB-001", atbilde.text)

    def test_laika_un_arejo_atslegu_ierobezojumi(self):
        laiks = tagad_utc()
        with self.app.app_context():
            for izsniegsana in (
                Izsniegsana(eksemplara_id=99999, darbinieka_id=self.konti[0]["id"]),
                Izsniegsana(eksemplara_id=self.eksemplari["URB-001"], darbinieka_id=99999),
                Izsniegsana(
                    eksemplara_id=self.eksemplari["URB-001"], darbinieka_id=self.konti[0]["id"],
                    panemsanas_laiks=laiks, atgriesanas_laiks=laiks - timedelta(minutes=1),
                ),
            ):
                db.session.add(izsniegsana)
                with self.assertRaises(IntegrityError):
                    db.session.commit()
                db.session.rollback()

    def test_sakumlapas_darbibas_saglaba_atlasi_un_atjauno_datus(self):
        klients = self.pieteikties()
        atlase = {"atpakal": "sakumlapa", "q": "URB-18", "kategorija": "Urbšana", "tikai_brivie": "1"}
        panemts = self.sutit_formu(klients, self.panemsanas_adrese(), **atlase)
        adrese = urlsplit(panemts.location)
        self.assertEqual(panemts.status_code, 302)
        self.assertEqual((adrese.scheme, adrese.netloc, adrese.path), ("", "", "/"))
        self.assertEqual(parse_qs(adrese.query), {"q": ["URB-18"], "kategorija": ["Urbšana"], "tikai_brivie": ["1"]})
        self.assertIn("Brīvi 2 no 3", klients.get(panemts.location).text)
        izsniegsanas_id = self.aktivas()[0][0]
        atgriezts = self.sutit_formu(klients, f"/izsniegsanas/{izsniegsanas_id}/atgriezt", **atlase)
        self.assertEqual(atgriezts.location, panemts.location)
        self.assertEqual(self.aktivas(), [])
        self.assertIn("Brīvi 3 no 3", klients.get(atgriezts.location).text)

    def test_sakumlapas_atgriesanas_merkis_neatcel_atlaujas_vai_csrf(self):
        ipasnieks = self.pieteikties(0)
        self.assertEqual(ipasnieks.post(self.panemsanas_adrese(), data={"atpakal": "sakumlapa"}).status_code, 400)
        self.assertEqual(self.aktivas(), [])
        self.sutit_formu(ipasnieks, self.panemsanas_adrese(), atpakal="sakumlapa")
        izsniegsanas_id = self.aktivas()[0][0]
        for konts in (1, 2):
            klients = self.pieteikties(konts)
            atbilde = self.sutit_formu(klients, f"/izsniegsanas/{izsniegsanas_id}/atgriezt", atpakal="sakumlapa")
            self.assertEqual(atbilde.status_code, 403)
        self.assertEqual(len(self.aktivas()), 1)

    def test_darbibas_atgriesanas_merkis_nevar_noradit_areju_adresi(self):
        klients = self.pieteikties()
        atbilde = self.sutit_formu(klients, self.panemsanas_adrese(), atpakal="https://example.org/")
        self.assertEqual(atbilde.location, f"/instrumenti/{self.veida_id}")
        izsniegsanas_id = self.aktivas()[0][0]
        atbilde = self.sutit_formu(klients, f"/izsniegsanas/{izsniegsanas_id}/atgriezt", atpakal="sakumlapa", q="https://example.org/")
        adrese = urlsplit(atbilde.location)
        self.assertEqual((adrese.scheme, adrese.netloc, adrese.path), ("", "", "/"))
        self.assertEqual(parse_qs(adrese.query), {"q": ["https://example.org/"]})

    def test_publiskaja_skata_nav_konta_piekluves_datu(self):
        klients = self.pieteikties()
        teksts = "<script>alert(1)</script>"
        with self.app.app_context():
            db.session.get(Darbinieks, self.konti[0]["id"]).vards = teksts
            db.session.commit()
        self.sutit_formu(klients, self.panemsanas_adrese())
        viesis = self.app.test_client()
        atbilde = viesis.get(f"/instrumenti/{self.veida_id}")
        self.assertNotIn(teksts, atbilde.text)
        self.assertIn("&lt;script&gt;", atbilde.text)
        with self.app.app_context():
            publiskie_dati = json.dumps(iegut_aktivas_izsniegsanas())
        for lauks in ("lietotajvards", "parole", "jaucejvertiba"):
            self.assertNotIn(self.konti[0][lauks], atbilde.text)
            self.assertNotIn(self.konti[0][lauks], publiskie_dati)


if __name__ == "__main__":
    unittest.main()
