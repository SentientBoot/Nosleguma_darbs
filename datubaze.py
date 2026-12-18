"""Instrumentu veidu un fizisko eksemplāru SQL tabulas."""

import sqlite3

from flask_sqlalchemy import SQLAlchemy
from sqlalchemy import event
from sqlalchemy.engine import Engine

db = SQLAlchemy()


@event.listens_for(Engine, "connect")
def ieslegt_sqlite_arejas_atslegas(savienojums, _ieraksts):
    # SQLite ārējo atslēgu pārbaude jāieslēdz katram jaunam savienojumam.
    if isinstance(savienojums, sqlite3.Connection):
        savienojums.execute("PRAGMA foreign_keys = ON")


class InstrumentaVeids(db.Model):
    __tablename__ = "instrumentu_veidi"

    id = db.Column(db.Integer, primary_key=True)
    nosaukums = db.Column(db.String(120), nullable=False)
    razotajs = db.Column(db.String(80), nullable=False)
    modelis = db.Column(db.String(100), nullable=False)
    kategorija = db.Column(db.String(80), nullable=False)
    apraksts = db.Column(db.Text, nullable=False, default="")

    eksemplari = db.relationship(
        "InstrumentaEksemplars",
        back_populates="veids",
        order_by="InstrumentaEksemplars.inventara_numurs",
        passive_deletes="all",
    )


class InstrumentaEksemplars(db.Model):
    __tablename__ = "instrumentu_eksemplari"

    id = db.Column(db.Integer, primary_key=True)
    inventara_numurs = db.Column(db.String(40), nullable=False, unique=True)
    veida_id = db.Column(
        db.Integer,
        db.ForeignKey("instrumentu_veidi.id", ondelete="RESTRICT"),
        nullable=False,
    )

    veids = db.relationship("InstrumentaVeids", back_populates="eksemplari")
