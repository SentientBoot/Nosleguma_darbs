"""Waitress serveris lokālai pārbaudei un Render palaišanai."""

import os

from sqlalchemy.exc import SQLAlchemyError
from waitress import serve

from app import create_app
from datubaze import db


def sagatavot_serveri(papildu_iestatijumi=None):
    app = create_app(papildu_iestatijumi)
    try:
        with app.app_context():
            # Izveido tikai trūkstošās tabulas; esošos datus nepārraksta.
            db.create_all()
    except SQLAlchemyError:
        raise RuntimeError("Neizdevās sagatavot datubāzi. Pārbaudi servera DATABASE_URL un datubāzes pieejamību.") from None
    return app


def palaist_serveri():
    app = sagatavot_serveri()
    try:
        ports = int(os.getenv("PORT", "5000"))
    except ValueError:
        raise ValueError("PORT jābūt veselam skaitlim.") from None
    if not 1 <= ports <= 65535:
        raise ValueError("PORT jābūt diapazonā no 1 līdz 65535.")
    opcijas = {
        "host": "0.0.0.0" if app.config["PUBLISKA_VIDE"] else "127.0.0.1",
        "port": ports,
        "threads": 4,
    }
    if app.config["RENDER_VIDE"]:
        # Uzticam platformas starpniekservera galvenes tikai Render vidē.
        opcijas.update({
            "trusted_proxy": "*",
            "trusted_proxy_count": 1,
            "trusted_proxy_headers": {"x-forwarded-for", "x-forwarded-proto"},
        })
    serve(app, **opcijas)


if __name__ == "__main__":
    palaist_serveri()
