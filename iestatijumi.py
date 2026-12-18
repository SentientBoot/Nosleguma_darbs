"""Privāto iestatījumu nolasīšana un lokālas sesiju atslēgas sagatavošana."""

from datetime import timedelta
import os
from pathlib import Path
import secrets
import ssl

from dotenv import dotenv_values, load_dotenv, set_key
from sqlalchemy.engine import make_url
from sqlalchemy.exc import ArgumentError

ENV_FAILS = Path(__file__).resolve().parent / ".env"


def ieladet_iestatijumus():
    render_vide = os.getenv("RENDER") == "true"
    publiska_vide = render_vide or os.getenv("APP_ENV") == "production"
    # Render vidē visi noslēpumi nāk no servera iestatījumiem.
    if not publiska_vide:
        load_dotenv(ENV_FAILS, override=False)
    publiska_vide = render_vide or os.getenv("APP_ENV") == "production"
    return {
        "SECRET_KEY": os.getenv("SECRET_KEY", ""),
        "SQLALCHEMY_DATABASE_URI": os.getenv("DATABASE_URL") or "sqlite:///instrumenti.db",
        "PUBLISKA_VIDE": publiska_vide,
        "RENDER_VIDE": render_vide,
        "SESSION_COOKIE_HTTPONLY": True,
        "SESSION_COOKIE_SAMESITE": "Lax",
        "SESSION_COOKIE_SECURE": publiska_vide,
        "PERMANENT_SESSION_LIFETIME": timedelta(hours=8),
        "MAX_CONTENT_LENGTH": 64 * 1024,
    }


def datubazes_savienojums(adrese, *, parbaudit_sertifikatu=False):
    """Pārveido PostgreSQL adresi pg8000 draiverim, neizvadot piekļuves datus."""
    try:
        adrese = make_url(adrese)
    except (ArgumentError, TypeError, ValueError):
        raise ValueError("DATABASE_URL nav derīga datubāzes adrese.") from None
    if adrese.drivername in ("postgres", "postgresql"):
        adrese = adrese.set(drivername="postgresql+pg8000")
    opcijas = {"pool_pre_ping": True}
    if adrese.drivername == "postgresql+pg8000":
        if not adrese.host or not adrese.database or not adrese.username:
            raise ValueError("PostgreSQL adresei vajadzīgs serveris, datubāze un piekļuves identifikators.")
        ssl_rezims = adrese.query.get("sslmode")
        if ssl_rezims not in (None, "require", "verify-full"):
            raise ValueError("Atbalstīti PostgreSQL TLS režīmi require un verify-full.")
        adrese = adrese.difference_update_query(["sslmode"])
        # Render iekšējais TLS izmanto pašparakstītu sertifikātu; ārējai pārnesei pārbaudām sertifikātu.
        tls = ssl.create_default_context() if parbaudit_sertifikatu or ssl_rezims == "verify-full" else True
        opcijas.update({
            "connect_args": {"ssl_context": tls, "timeout": 10},
            "client_encoding": "utf8",
        })
    elif adrese.drivername not in ("sqlite", "sqlite+pysqlite"):
        raise ValueError("Atbalstīta SQLite vai PostgreSQL datubāze ar pg8000 draiveri.")
    return adrese, opcijas


def sagatavot_lokalos_iestatijumus():
    dati = dotenv_values(ENV_FAILS) if ENV_FAILS.exists() else {}
    atslega = dati.get("SECRET_KEY") or ""
    if atslega:
        if len(atslega) < 32:
            raise ValueError("Esošā SECRET_KEY ir pārāk īsa. Tā netika pārrakstīta.")
        print("Lokālā sesiju atslēga jau ir sagatavota; tā netika mainīta.")
        return

    if not ENV_FAILS.exists():
        with ENV_FAILS.open("x", encoding="utf-8") as fails:
            fails.write(
                "# Privāti lokālie iestatījumi. Šo failu neiekļauj Git vai ZIP.\n"
                "APP_ENV=development\n"
                "DATABASE_URL=\n"
            )
    set_key(str(ENV_FAILS), "SECRET_KEY", secrets.token_urlsafe(48))
    print("Sesiju atslēga saglabāta tikai lokālajā .env failā. Tās vērtība netiek izvadīta.")


if __name__ == "__main__":
    sagatavot_lokalos_iestatijumus()
