"""Privāto iestatījumu nolasīšana un lokālas sesiju atslēgas sagatavošana."""

from datetime import timedelta
import os
from pathlib import Path
import secrets

from dotenv import dotenv_values, load_dotenv, set_key

ENV_FAILS = Path(__file__).resolve().parent / ".env"


def ieladet_iestatijumus():
    # Servera vides mainīgajiem ir priekšroka pār lokālo .env failu.
    load_dotenv(ENV_FAILS, override=False)
    return {
        "SECRET_KEY": os.getenv("SECRET_KEY", ""),
        "SQLALCHEMY_DATABASE_URI": os.getenv("DATABASE_URL") or "sqlite:///instrumenti.db",
        "SESSION_COOKIE_HTTPONLY": True,
        "SESSION_COOKIE_SAMESITE": "Lax",
        "SESSION_COOKIE_SECURE": os.getenv("APP_ENV") == "production",
        "PERMANENT_SESSION_LIFETIME": timedelta(hours=8),
        "MAX_CONTENT_LENGTH": 64 * 1024,
    }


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
