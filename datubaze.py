"""Instrumentu veidu un fizisko eksemplāru SQL tabulas."""

import sqlite3

from flask_sqlalchemy import SQLAlchemy
from flask_login import UserMixin
from sqlalchemy import event
from sqlalchemy.engine import Engine
from werkzeug.security import check_password_hash, generate_password_hash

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


class Darbinieks(UserMixin, db.Model):
    __tablename__ = "darbinieki"

    id = db.Column(db.Integer, primary_key=True)
    lietotajvards = db.Column(db.String(80), nullable=False, unique=True)
    vards = db.Column(db.String(120), nullable=False)
    paroles_jaucejvertiba = db.Column(db.String(255), nullable=False)
    ir_administrators = db.Column(db.Boolean, nullable=False, default=False)

    def iestatit_paroli(self, parole):
        if not 12 <= len(parole) <= 128:
            raise ValueError("Parolei jābūt 12–128 rakstzīmēm.")
        self.paroles_jaucejvertiba = generate_password_hash(parole)

    def parbaudit_paroli(self, parole):
        if not 1 <= len(parole) <= 128:
            return False
        return check_password_hash(self.paroles_jaucejvertiba, parole)
