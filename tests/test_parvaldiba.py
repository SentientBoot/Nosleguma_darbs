"""Administratora formu pārbaudes atsevišķās pagaidu datubāzēs."""

from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import re
import secrets
from tempfile import TemporaryDirectory
from threading import Barrier
import unittest

from app import create_app
from datubaze import Darbinieks, InstrumentaEksemplars, InstrumentaVeids, Izsniegsana, db
from sakumdati import ievietot_sakumdatus


class ParvaldibasParbaudes(unittest.TestCase):
    def setUp(self):
        lokalie_dati = Path(__file__).resolve().parents[1] / "instance"
        lokalie_dati.mkdir(exist_ok=True)
        pagaidu_mape = TemporaryDirectory(prefix="parvaldibas-tests-", dir=lokalie_dati)
        self.addCleanup(pagaidu_mape.cleanup)
        datubazes_cels = Path(pagaidu_mape.name).resolve()
        self.assertTrue(datubazes_cels.is_relative_to(lokalie_dati.resolve()))
        self.app = create_app({
            "TESTING": True,
            "SECRET_KEY": secrets.token_urlsafe(48),
            "SQLALCHEMY_DATABASE_URI": "sqlite:///" + (datubazes_cels / "tests.db").as_posix(),
            "SESSION_COOKIE_SECURE": False,
        })
        self.addCleanup(self.aizvert_datubazi)
        self.konti = []
        with self.app.app_context():
            db.create_all()
            ievietot_sakumdatus()
            for administrators in (False, True):
                parole = secrets.token_urlsafe(24)
                darbinieks = Darbinieks(
                    lietotajvards=secrets.token_hex(10),
                    vards="Demonstrācija " + secrets.token_hex(6),
                    ir_administrators=administrators,
                )
                darbinieks.iestatit_paroli(parole)
                db.session.add(darbinieks)
                db.session.flush()
                self.konti.append((darbinieks.id, darbinieks.lietotajvards, parole))
            db.session.commit()
            self.eksemplara_id = db.session.scalar(db.select(InstrumentaEksemplars.id).where(
                InstrumentaEksemplars.inventara_numurs == "URB-001"
            ))
            self.veida_id = db.session.get(InstrumentaEksemplars, self.eksemplara_id).veida_id
            self.cita_veida_id = db.session.scalar(db.select(InstrumentaEksemplars.veida_id).where(
                InstrumentaEksemplars.inventara_numurs == "PER-001"
            ))
        self.administrators = self.pieteikties(1)
        self.darbinieks = self.pieteikties(0)
        self.jauns = "/parvaldiba/veidi/jauns"
        self.labot = f"/parvaldiba/veidi/{self.veida_id}/labot"
        self.pievienot = f"/parvaldiba/veidi/{self.veida_id}/eksemplari/jauns"

    def aizvert_datubazi(self):
        with self.app.app_context():
            db.session.remove()
            db.engine.dispose()

    def csrf_tokens(self, atbilde):
        atrasts = re.search(r'name="csrf_token" value="([^"]+)"', atbilde.text)
        self.assertIsNotNone(atrasts)
        return atrasts.group(1)

    def pieteikties(self, numurs):
        klients = self.app.test_client()
        _id, lietotajvards, parole = self.konti[numurs]
        tokens = self.csrf_tokens(klients.get("/pieteikties"))
        self.assertEqual(klients.post("/pieteikties", data={
            "csrf_token": tokens, "lietotajvards": lietotajvards, "parole": parole,
        }).status_code, 302)
        return klients

    def sutit_formu(self, klients, adrese, lauki):
        tokens = self.csrf_tokens(klients.get("/mans-konts"))
        return klients.post(adrese, data={**lauki, "csrf_token": tokens})

    @staticmethod
    def derigi_lauki():
        return {
            "nosaukums": "Demonstrācijas instruments",
            "razotajs": "Paraugs",
            "modelis": "MOD-1",
            "kategorija": "Montāža",
            "apraksts": "Izdomāti dati pārbaudei.",
        }

    def skaits(self, modelis):
        with self.app.app_context():
            return db.session.scalar(db.select(db.func.count(modelis.id)))

    def test_tikai_administrators_var_atvert_un_sutit_formas(self):
        self.assertEqual(self.administrators.get("/parvaldiba").status_code, 200)
        viesis = self.app.test_client()
        tokens = self.csrf_tokens(viesis.get("/pieteikties"))
        for adrese in (self.jauns, self.labot, self.pievienot):
            self.assertEqual(self.administrators.get(adrese).status_code, 200)
            self.assertEqual(viesis.get(adrese).status_code, 302)
            self.assertEqual(self.darbinieks.get(adrese).status_code, 403)
            self.assertEqual(self.sutit_formu(self.darbinieks, adrese, self.derigi_lauki()).status_code, 403)
            self.assertEqual(viesis.post(adrese, data={"csrf_token": tokens}).status_code, 302)
        self.assertEqual(self.skaits(InstrumentaVeids), 6)
        self.assertEqual(self.skaits(InstrumentaEksemplars), 15)

    def test_jauns_veids_un_neatlautie_papildu_lauki(self):
        dati = {**self.derigi_lauki(), "id": self.veida_id, "ir_administrators": "true"}
        dati["nosaukums"] = "  Demonstrācijas instruments  "
        dati["apraksts"] = ""
        atbilde = self.sutit_formu(self.administrators, self.jauns, dati)
        self.assertEqual(atbilde.status_code, 302)
        jaunais_id = int(atbilde.location.rsplit("/", 1)[1])
        self.assertNotEqual(jaunais_id, self.veida_id)
        with self.app.app_context():
            veids = db.session.get(InstrumentaVeids, jaunais_id)
            self.assertEqual(veids.nosaukums, "Demonstrācijas instruments")
            self.assertEqual(veids.apraksts, "")
            self.assertEqual(len(veids.eksemplari), 0)
            self.assertFalse(db.session.get(Darbinieks, self.konti[0][0]).ir_administrators)
        self.assertEqual(self.skaits(InstrumentaVeids), 7)
        self.assertEqual(self.skaits(InstrumentaEksemplars), 15)
        self.assertEqual(self.skaits(Darbinieks), 2)

    def test_obligatie_lauki_un_garumi_tiek_parbauditi_serveri(self):
        nederigie = [
            ("nosaukums", "   "), ("razotajs", ""), ("modelis", " "), ("kategorija", ""),
            ("nosaukums", "x" * 121), ("razotajs", "x" * 81),
            ("modelis", "x" * 101), ("kategorija", "x" * 81),
            ("apraksts", "x" * 2001), ("nosaukums", "Nederīgs\x00teksts"),
        ]
        for lauks, vertiba in nederigie:
            with self.subTest(lauks=lauks, garums=len(vertiba)):
                dati = {**self.derigi_lauki(), lauks: vertiba}
                atbilde = self.sutit_formu(self.administrators, self.jauns, dati)
                self.assertEqual(atbilde.status_code, 400)
                self.assertIn('role="alert"', atbilde.text)
                self.assertEqual(self.skaits(InstrumentaVeids), 6)

    def test_kludaina_labosana_nemaina_nevienu_lauku(self):
        with self.app.app_context():
            veids = db.session.get(InstrumentaVeids, self.veida_id)
            pirms = (veids.nosaukums, veids.razotajs, veids.modelis, veids.kategorija, veids.apraksts)
        dati = {**self.derigi_lauki(), "nosaukums": " ", "modelis": "Saglabājams teksts"}
        atbilde = self.sutit_formu(self.administrators, self.labot, dati)
        self.assertEqual(atbilde.status_code, 400)
        self.assertIn('value="Saglabājams teksts"', atbilde.text)
        with self.app.app_context():
            veids = db.session.get(InstrumentaVeids, self.veida_id)
            self.assertEqual((veids.nosaukums, veids.razotajs, veids.modelis, veids.kategorija, veids.apraksts), pirms)

    def test_labosana_saglaba_saistibas_un_eksemplars_atjauno_pieejamibu(self):
        self.sutit_formu(self.darbinieks, f"/eksemplari/{self.eksemplara_id}/panemt", {})
        with self.app.app_context():
            izsniegsana = db.session.scalar(db.select(Izsniegsana))
            izsniegsanas_id = izsniegsana.id
            panemsanas_laiks = izsniegsana.panemsanas_laiks
        dati = self.derigi_lauki()
        self.assertEqual(self.sutit_formu(self.administrators, self.labot, dati).status_code, 302)
        self.assertIn(dati["nosaukums"], self.darbinieks.get("/mani-instrumenti").text)
        with self.app.app_context():
            izsniegsana = db.session.get(Izsniegsana, izsniegsanas_id)
            self.assertEqual(izsniegsana.panemsanas_laiks, panemsanas_laiks)
            self.assertIsNone(izsniegsana.atgriesanas_laiks)
            self.assertEqual(izsniegsana.eksemplars.veida_id, self.veida_id)
        atbilde = self.sutit_formu(self.administrators, self.pievienot, {
            "inventara_numurs": " urb-004 ", "veida_id": self.cita_veida_id,
        })
        self.assertEqual(atbilde.status_code, 302)
        with self.app.app_context():
            eksemplars = db.session.scalar(db.select(InstrumentaEksemplars).where(
                InstrumentaEksemplars.inventara_numurs == "URB-004"
            ))
            self.assertEqual(eksemplars.veida_id, self.veida_id)
        self.assertIn("Brīvi 3 no 4", self.administrators.get(f"/instrumenti/{self.veida_id}").text)
        self.assertIn(dati["nosaukums"], self.administrators.get("/", query_string={"q": "URB-004"}).text)
        self.assertEqual(self.skaits(Izsniegsana), 1)

    def test_inventara_numura_formats_un_globali_dublikati(self):
        for numurs in ("", "!", "---", "AB", "A B", "x" * 41, "urb-001"):
            with self.subTest(numurs=numurs):
                atbilde = self.sutit_formu(self.administrators, self.pievienot, {"inventara_numurs": numurs})
                self.assertEqual(atbilde.status_code, 400)
                self.assertEqual(self.skaits(InstrumentaEksemplars), 15)
        cita_adrese = f"/parvaldiba/veidi/{self.cita_veida_id}/eksemplari/jauns"
        atbilde = self.sutit_formu(self.administrators, cita_adrese, {"inventara_numurs": "URB-001"})
        self.assertEqual(atbilde.status_code, 400)
        self.assertIn("jau pastāv", atbilde.text)
        self.assertIn('value="URB-001"', atbilde.text)

    def test_csrf_un_neeksistejosi_ieraksti(self):
        for adrese in (self.jauns, self.labot, self.pievienot):
            self.assertEqual(self.administrators.post(adrese, data=self.derigi_lauki()).status_code, 400)
        for adrese in (
            "/parvaldiba/veidi/0/labot", "/parvaldiba/veidi/99999/labot",
            "/parvaldiba/veidi/99999/eksemplari/jauns",
            "/parvaldiba/veidi/999999999999999999999999999999/labot",
        ):
            self.assertEqual(self.administrators.get(adrese).status_code, 404)
            self.assertEqual(self.sutit_formu(self.administrators, adrese, self.derigi_lauki()).status_code, 404)
        self.assertEqual(self.skaits(InstrumentaVeids), 6)
        self.assertEqual(self.skaits(InstrumentaEksemplars), 15)

    def test_html_teksts_tiek_drosi_attelots_forma_un_publiski(self):
        teksts = "<script>alert(1)</script>"
        dati = {**self.derigi_lauki(), "nosaukums": teksts, "modelis": ""}
        nederiga = self.sutit_formu(self.administrators, self.jauns, dati)
        self.assertEqual(nederiga.status_code, 400)
        self.assertNotIn(teksts, nederiga.text)
        self.assertIn("&lt;script&gt;", nederiga.text)
        dati["modelis"] = "HTML pārbaude"
        saglabata = self.sutit_formu(self.administrators, self.jauns, dati)
        self.assertEqual(saglabata.status_code, 302)
        publiska = self.app.test_client().get(saglabata.location)
        self.assertNotIn(teksts, publiska.text)
        self.assertIn("&lt;script&gt;", publiska.text)

    def test_vienlaicigi_dublikati_nerada_divus_eksemplarus(self):
        klienti = [self.administrators, self.pieteikties(1)]
        tokens = [self.csrf_tokens(klients.get("/mans-konts")) for klients in klienti]
        barjera = Barrier(2, timeout=10)

        def meginat(numurs):
            barjera.wait()
            return klienti[numurs].post(self.pievienot, data={
                "csrf_token": tokens[numurs], "inventara_numurs": "URB-004",
            }).status_code

        with ThreadPoolExecutor(max_workers=2) as izpilditajs:
            rezultati = list(izpilditajs.map(meginat, (0, 1)))
        self.assertEqual(sorted(rezultati), [302, 400])
        self.assertEqual(self.skaits(InstrumentaEksemplars), 16)


if __name__ == "__main__":
    unittest.main()
