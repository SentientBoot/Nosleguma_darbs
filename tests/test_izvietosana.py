"""Servera konfigurācija un datu pārnese izolētās pagaidu datubāzēs."""

from contextlib import redirect_stdout
from datetime import datetime, timezone
import hashlib
from io import StringIO
import os
from pathlib import Path
import secrets
import sqlite3
import ssl
from tempfile import TemporaryDirectory
from types import SimpleNamespace
import unittest
from unittest.mock import patch

from sqlalchemy import create_engine, func, select, text
from sqlalchemy.engine import URL
from sqlalchemy.exc import IntegrityError, OperationalError

from app import create_app
from datubaze import Darbinieks, InstrumentaEksemplars, InstrumentaVeids, Izsniegsana, db
from iestatijumi import datubazes_savienojums, ieladet_iestatijumus
from parnest_datus import ParnesesKluda, nolasit_avotu, palaist_parnesi, parnest_datus
from server import palaist_serveri, sagatavot_serveri


class IestatijumuParbaudes(unittest.TestCase):
    def adrese(self, draiveris="postgresql", **papildu):
        return URL.create(
            draiveris, username=secrets.token_hex(8), password=secrets.token_urlsafe(24),
            host="datubaze.invalid", database="parbaude", **papildu,
        )

    def test_postgres_adreses_un_obligats_tls(self):
        for draiveris in ("postgres", "postgresql", "postgresql+pg8000"):
            ar_paroli = self.adrese(draiveris, query={"sslmode": "require"})
            adrese, opcijas = datubazes_savienojums(ar_paroli)
            self.assertEqual(adrese.drivername, "postgresql+pg8000")
            self.assertEqual(adrese.password, ar_paroli.password)
            self.assertNotIn("sslmode", adrese.query)
            self.assertIs(opcijas["connect_args"]["ssl_context"], True)
            self.assertTrue(opcijas["pool_pre_ping"])
        for papildu in ({"parbaudit_sertifikatu": True}, {}):
            tls_adrese = self.adrese(query={"sslmode": "verify-full"})
            _adrese, opcijas = datubazes_savienojums(tls_adrese, **papildu)
            tls = opcijas["connect_args"]["ssl_context"]
            self.assertIsInstance(tls, ssl.SSLContext)
            self.assertEqual(tls.verify_mode, ssl.CERT_REQUIRED)
            self.assertTrue(tls.check_hostname)

    def test_nederigas_adreses_neatklaj_paroli(self):
        for adrese in (
            self.adrese(query={"sslmode": "disable"}),
            self.adrese().set(host=""), self.adrese("mysql"),
        ):
            with self.assertRaises(ValueError) as kluda:
                datubazes_savienojums(adrese)
            self.assertNotIn(adrese.password, str(kluda.exception))
            self.assertNotIn(adrese.username, str(kluda.exception))
        for adrese in ("", None, "nav-datubazes-adrese"):
            with self.assertRaises(ValueError):
                datubazes_savienojums(adrese)

    def test_publiska_vide_nelasa_lokalo_env_un_nelieto_sqlite(self):
        for vide in ({"APP_ENV": "production"}, {"RENDER": "true"}):
            with patch.dict(os.environ, vide, clear=True), patch("iestatijumi.load_dotenv") as lasit:
                iestatijumi = ieladet_iestatijumus()
                self.assertTrue(iestatijumi["SESSION_COOKIE_SECURE"])
                self.assertTrue(iestatijumi["PUBLISKA_VIDE"])
                lasit.assert_not_called()
                with self.assertRaisesRegex(RuntimeError, "SECRET_KEY"):
                    create_app()
                with self.assertRaisesRegex(RuntimeError, "PostgreSQL"):
                    create_app({"SECRET_KEY": secrets.token_urlsafe(48)})

    def test_postgresql_lietotne_izveidojas_bez_savienojuma_ar_serveri(self):
        adrese = self.adrese()
        vide = {
            "APP_ENV": "production", "SECRET_KEY": secrets.token_urlsafe(48),
            "DATABASE_URL": adrese.render_as_string(hide_password=False),
        }
        with patch.dict(os.environ, vide, clear=True), patch("iestatijumi.load_dotenv"):
            app = create_app()
            with app.app_context():
                self.assertEqual(db.engine.dialect.name, "postgresql")
                self.assertEqual(db.engine.dialect.driver, "pg8000")
                db.engine.dispose()

    def test_waitress_ports_un_starpniekserveris(self):
        for publiska, render in ((False, False), (True, True), (True, False)):
            app = SimpleNamespace(config={"PUBLISKA_VIDE": publiska, "RENDER_VIDE": render})
            with patch("server.sagatavot_serveri", return_value=app), patch("server.serve") as serve:
                with patch.dict(os.environ, {"PORT": "10000"}, clear=True):
                    palaist_serveri()
                self.assertEqual(serve.call_args.kwargs["port"], 10000)
                self.assertEqual(serve.call_args.kwargs["host"], "0.0.0.0" if publiska else "127.0.0.1")
                self.assertEqual("trusted_proxy" in serve.call_args.kwargs, render)
                for ports in ("nav-ports", "0", "65536"):
                    serve.reset_mock()
                    with patch.dict(os.environ, {"PORT": ports}, clear=True), self.assertRaises(ValueError):
                        palaist_serveri()
                    serve.assert_not_called()


class PagaiduDati(unittest.TestCase):
    def setUp(self):
        sakne = Path(__file__).resolve().parents[1] / "instance"
        sakne.mkdir(exist_ok=True)
        pagaidu = TemporaryDirectory(prefix="izvietosanas-tests-", dir=sakne)
        self.addCleanup(pagaidu.cleanup)
        self.mape = Path(pagaidu.name).resolve()
        self.assertTrue(self.mape.is_relative_to(sakne.resolve()))


class ServeraParbaudes(PagaiduDati):
    def setUp(self):
        super().setUp()
        self.iestatijumi = {
            "TESTING": True, "SECRET_KEY": secrets.token_urlsafe(48),
            "SQLALCHEMY_DATABASE_URI": "sqlite:///" + (self.mape / "serveris.db").as_posix(),
            "PUBLISKA_VIDE": False, "RENDER_VIDE": False,
        }
        self.app = create_app(self.iestatijumi)
        self.addCleanup(self.aizvert, self.app)

    @staticmethod
    def aizvert(app):
        with app.app_context():
            db.session.remove()
            db.engine.dispose()

    def test_health_parbauda_datubazi_un_neizvada_kludas_detaljas(self):
        klients = self.app.test_client()
        self.assertEqual(klients.get("/health").status_code, 503)
        with self.app.app_context():
            db.create_all()
        atbilde = klients.get("/health")
        self.assertEqual(atbilde.status_code, 200)
        self.assertEqual(atbilde.json, {"status": "ok"})
        privats = secrets.token_urlsafe(24)
        with patch("app.inspect", side_effect=OperationalError(privats, {}, Exception(privats))):
            atbilde = klients.get("/health")
        self.assertEqual(atbilde.status_code, 503)
        self.assertEqual(atbilde.json, {"status": "unavailable"})
        self.assertNotIn(privats, atbilde.text)

    def test_serveris_neseta_datus_un_saglaba_esosos_atkartota_palaisana(self):
        pirma = sagatavot_serveri(self.iestatijumi)
        self.addCleanup(self.aizvert, pirma)
        with pirma.app_context():
            for tabula in db.metadata.sorted_tables:
                self.assertEqual(db.session.scalar(select(func.count()).select_from(tabula)), 0)
            veids = InstrumentaVeids(id=37, nosaukums="Paraugs", razotajs="Paraugs", modelis="MOD", kategorija="Tests")
            db.session.add(veids)
            db.session.commit()
        otra = sagatavot_serveri(self.iestatijumi)
        self.addCleanup(self.aizvert, otra)
        with otra.app_context():
            self.assertEqual(db.session.get(InstrumentaVeids, 37).nosaukums, "Paraugs")
            self.assertEqual(db.session.scalar(select(func.count()).select_from(InstrumentaVeids)), 1)
        self.assertEqual(otra.test_client().get("/health").status_code, 200)


class ParnesesParbaudes(PagaiduDati):
    def setUp(self):
        super().setUp()
        self.avota_fails = self.mape / "avots.db"
        self.avots = create_engine("sqlite:///" + self.avota_fails.as_posix())
        self.merkis = create_engine("sqlite:///" + (self.mape / "merkis.db").as_posix())
        self.addCleanup(self.avots.dispose)
        self.addCleanup(self.merkis.dispose)
        db.metadata.create_all(self.avots)
        self.parole = secrets.token_urlsafe(24)
        konts = Darbinieks()
        konts.iestatit_paroli(self.parole)
        self.jaucejvertiba = konts.paroles_jaucejvertiba
        self.laiks = datetime(2026, 12, 1, 10, 0, tzinfo=timezone.utc)
        with self.avots.begin() as s:
            s.execute(Darbinieks.__table__.insert(), {
                "id": 8, "lietotajvards": secrets.token_hex(8), "vards": "Izdomāts darbinieks",
                "paroles_jaucejvertiba": self.jaucejvertiba, "ir_administrators": True,
            })
            s.execute(InstrumentaVeids.__table__.insert(), {
                "id": 14, "nosaukums": "Pārbaudes urbis", "razotajs": "Paraugs",
                "modelis": "MOD", "kategorija": "Urbšana", "apraksts": "Izdomāts instruments",
            })
            s.execute(InstrumentaEksemplars.__table__.insert(), {"id": 21, "veida_id": 14, "inventara_numurs": "TEST-021"})
            s.execute(Izsniegsana.__table__.insert(), [
                {"id": 35, "darbinieka_id": 8, "eksemplara_id": 21, "panemsanas_laiks": self.laiks, "atgriesanas_laiks": self.laiks},
                {"id": 39, "darbinieka_id": 8, "eksemplara_id": 21, "panemsanas_laiks": self.laiks, "atgriesanas_laiks": None},
            ])

    def test_parnese_saglaba_saistes_id_konta_hash_un_utc_datumus(self):
        pirms = hashlib.sha256(self.avota_fails.read_bytes()).digest()
        lasitajs = create_engine("sqlite://", creator=lambda: sqlite3.connect(
            self.avota_fails.as_uri() + "?mode=ro", uri=True,
        ))
        self.addCleanup(lasitajs.dispose)
        skaits = parnest_datus(lasitajs, self.merkis)
        self.assertEqual(skaits, {"darbinieki": 1, "instrumentu_veidi": 1, "instrumentu_eksemplari": 1, "izsniegsanas": 2})
        self.assertEqual(nolasit_avotu(self.avots), nolasit_avotu(self.merkis))
        self.assertEqual(hashlib.sha256(self.avota_fails.read_bytes()).digest(), pirms)
        dati = nolasit_avotu(self.merkis)
        self.assertEqual(dati["izsniegsanas"][0]["panemsanas_laiks"], self.laiks)
        konts = Darbinieks(paroles_jaucejvertiba=dati["darbinieki"][0]["paroles_jaucejvertiba"])
        self.assertTrue(konts.parbaudit_paroli(self.parole))
        with self.assertRaisesRegex(ParnesesKluda, "nav tukša"):
            parnest_datus(self.avots, self.merkis)
        self.assertEqual(nolasit_avotu(self.avots), nolasit_avotu(self.merkis))

    def test_kluda_atcel_visu_datu_ievietosanu(self):
        db.metadata.create_all(self.merkis)
        with self.merkis.begin() as s:
            s.exec_driver_sql("CREATE TRIGGER partraukt BEFORE INSERT ON izsniegsanas BEGIN SELECT RAISE(ABORT, 'Parbaudes atteikums'); END")
        with self.assertRaises(IntegrityError):
            parnest_datus(self.avots, self.merkis)
        self.assertTrue(all(not rindas for rindas in nolasit_avotu(self.merkis).values()))

    def test_nezinamas_merka_tabulas_netiek_aiztiktas(self):
        with self.merkis.begin() as s:
            s.execute(text("CREATE TABLE cita_tabula (id INTEGER PRIMARY KEY)"))
        with self.assertRaisesRegex(ParnesesKluda, "citas tabulas"):
            parnest_datus(self.avots, self.merkis)

    def test_komanda_noraida_sqlite_merki_un_neatklaj_savienojuma_kludu(self):
        for adrese in ("sqlite:///nav-merkis.db", secrets.token_urlsafe(24)):
            izvade = StringIO()
            with patch.dict(os.environ, {"PARNESES_DATABASE_URL": adrese}, clear=True):
                with patch("parnest_datus.load_dotenv"), patch("parnest_datus.create_engine") as dzinejs:
                    with redirect_stdout(izvade):
                        self.assertEqual(palaist_parnesi(), 1)
                    dzinejs.assert_not_called()
            self.assertNotIn(adrese, izvade.getvalue())


if __name__ == "__main__":
    unittest.main()
