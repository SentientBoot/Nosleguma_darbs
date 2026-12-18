"""Privāta vienreizēja SQLite datu pārnese uz tukšu PostgreSQL datubāzi."""

from datetime import datetime, timezone
import os
from pathlib import Path
import sqlite3

from dotenv import load_dotenv
from sqlalchemy import create_engine, func, inspect, select, text
from sqlalchemy.exc import SQLAlchemyError

from datubaze import db
from iestatijumi import ENV_FAILS, datubazes_savienojums


class ParnesesKluda(ValueError):
    """Saprotams pārneses atteikums bez privātām datu vērtībām."""


def nolasit_avotu(dzinejs):
    """Nolasa visas četras tabulas vienā datubāzes momentuzņēmumā."""
    dati = {}
    with dzinejs.connect() as savienojums:
        # SQLite SELECT bez skaidra BEGIN ne vienmēr sāk lasīšanas transakciju.
        if dzinejs.dialect.name == "sqlite":
            savienojums.exec_driver_sql("BEGIN")
        if not set(db.metadata.tables).issubset(inspect(savienojums).get_table_names()):
            raise ParnesesKluda("Avota datubāzē trūkst sistēmas tabulu.")
        for tabula in db.metadata.sorted_tables:
            rindas = []
            for ieraksts in savienojums.execute(select(tabula).order_by(tabula.c.id)).mappings():
                rinda = dict(ieraksts)
                for lauks, vertiba in rinda.items():
                    # SQLite glabātie lietotnes datumi ir UTC bez laika joslas atzīmes.
                    if isinstance(vertiba, datetime) and vertiba.tzinfo is None:
                        rinda[lauks] = vertiba.replace(tzinfo=timezone.utc)
                rindas.append(rinda)
            dati[tabula.name] = rindas
    return dati


def parnest_datus(avota_dzinejs, merka_dzinejs):
    """Ievieto saistītos datus vienā transakcijā; esošus datus neaiztiek."""
    dati = nolasit_avotu(avota_dzinejs)
    with merka_dzinejs.begin() as savienojums:
        esosas = set(inspect(savienojums).get_table_names())
        if esosas - set(db.metadata.tables):
            raise ParnesesKluda("Mērķī ir citas tabulas. Izmanto atsevišķu tukšu datubāzi.")
        db.metadata.create_all(savienojums)
        if merka_dzinejs.dialect.name == "postgresql":
            tabulu_vardi = ", ".join(
                merka_dzinejs.dialect.identifier_preparer.quote(t.name)
                for t in db.metadata.sorted_tables
            )
            # Neļaujam vietnes ierakstīšanai sacensties ar tukšuma pārbaudi un pārnesi.
            savienojums.execute(text(f"LOCK TABLE {tabulu_vardi} IN EXCLUSIVE MODE"))
        for tabula in db.metadata.sorted_tables:
            if savienojums.scalar(select(func.count()).select_from(tabula)):
                raise ParnesesKluda("Mērķa datubāze nav tukša. Pārnese netika veikta.")
        for tabula in db.metadata.sorted_tables:
            if dati[tabula.name]:
                savienojums.execute(tabula.insert(), dati[tabula.name])
        for tabula in db.metadata.sorted_tables:
            if savienojums.scalar(select(func.count()).select_from(tabula)) != len(dati[tabula.name]):
                raise ParnesesKluda("Ierakstu skaits nesakrīt. Pārnese atcelta.")
            if merka_dzinejs.dialect.name == "postgresql":
                # Pēc ID pārneses nākamajam jaunajam ierakstam jāsaņem brīvs ID.
                vards = merka_dzinejs.dialect.identifier_preparer.quote(tabula.name)
                savienojums.execute(text(
                    "SELECT setval(pg_get_serial_sequence(:tabula, 'id'), "
                    f"COALESCE((SELECT MAX(id) FROM {vards}), 1), "
                    f"EXISTS(SELECT 1 FROM {vards}))"
                ), {"tabula": tabula.name})
    return {vards: len(rindas) for vards, rindas in dati.items()}


def palaist_parnesi():
    """Adreses vērtību nolasa privāti; izvadē nav kontu, paroļu vai datu rindu."""
    avots = merkis = None
    try:
        load_dotenv(ENV_FAILS, override=False)
        adrese = os.getenv("PARNESES_DATABASE_URL", "")
        if not adrese:
            raise ParnesesKluda("Privātajos iestatījumos jānorāda PARNESES_DATABASE_URL.")
        try:
            adrese, opcijas = datubazes_savienojums(adrese, parbaudit_sertifikatu=True)
        except ValueError:
            raise ParnesesKluda("Pārneses datubāzes adrese nav derīga vai izmanto neatbalstītu TLS režīmu.") from None
        if adrese.get_backend_name() != "postgresql":
            raise ParnesesKluda("Pārneses mērķim jābūt PostgreSQL datubāzei.")
        avota_fails = Path(__file__).resolve().parent / "instance" / "instrumenti.db"
        if not avota_fails.is_file():
            raise ParnesesKluda("Lokālā avota datubāze nav atrasta.")
        # SQLite atveram tikai lasīšanai, lai pārnese nevar mainīt avota failu.
        avots = create_engine("sqlite://", creator=lambda: sqlite3.connect(
            avota_fails.as_uri() + "?mode=ro", uri=True,
        ))
        merkis = create_engine(adrese, hide_parameters=True, **opcijas)
        skaits = parnest_datus(avots, merkis)
    except ParnesesKluda as kluda:
        print(str(kluda))
        return 1
    except (SQLAlchemyError, OSError, sqlite3.Error, ValueError):
        print("Pārnese neizdevās. Pārbaudi savienojumu, sertifikātu un datubāzes saderību; dati netiek izvadīti.")
        return 1
    finally:
        for dzinejs in (avots, merkis):
            if dzinejs is not None:
                dzinejs.dispose()
    print("Dati pārnesti. Avota datubāze nav mainīta.")
    for tabula, daudzums in skaits.items():
        print(f"{tabula}: {daudzums}")
    return 0


if __name__ == "__main__":
    raise SystemExit(palaist_parnesi())
