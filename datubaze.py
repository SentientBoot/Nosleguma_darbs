"""Instrumentu, darbinieku un izsniegšanas SQL tabulas."""

from datetime import datetime, timezone
import sqlite3

from flask_sqlalchemy import SQLAlchemy
from flask_login import UserMixin
from sqlalchemy import CheckConstraint, Index, event, text
from sqlalchemy.engine import Engine
from werkzeug.security import check_password_hash, generate_password_hash

db = SQLAlchemy()


def tagad_utc():
    return datetime.now(timezone.utc)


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
    izsniegsanas = db.relationship(
        "Izsniegsana", back_populates="eksemplars", passive_deletes="all"
    )


class Darbinieks(UserMixin, db.Model):
    __tablename__ = "darbinieki"

    id = db.Column(db.Integer, primary_key=True)
    lietotajvards = db.Column(db.String(80), nullable=False, unique=True)
    vards = db.Column(db.String(120), nullable=False)
    paroles_jaucejvertiba = db.Column(db.String(255), nullable=False)
    ir_administrators = db.Column(db.Boolean, nullable=False, default=False)
    izsniegsanas = db.relationship(
        "Izsniegsana", back_populates="darbinieks", passive_deletes="all"
    )

    def iestatit_paroli(self, parole):
        if not 12 <= len(parole) <= 128:
            raise ValueError("Parolei jābūt 12–128 rakstzīmēm.")
        self.paroles_jaucejvertiba = generate_password_hash(parole)

    def parbaudit_paroli(self, parole):
        if not 1 <= len(parole) <= 128:
            return False
        return check_password_hash(self.paroles_jaucejvertiba, parole)


class Izsniegsana(db.Model):
    __tablename__ = "izsniegsanas"

    id = db.Column(db.Integer, primary_key=True)
    eksemplara_id = db.Column(
        db.Integer, db.ForeignKey("instrumentu_eksemplari.id", ondelete="RESTRICT"),
        nullable=False, index=True,
    )
    darbinieka_id = db.Column(
        db.Integer, db.ForeignKey("darbinieki.id", ondelete="RESTRICT"),
        nullable=False, index=True,
    )
    panemsanas_laiks = db.Column(db.DateTime(timezone=True), nullable=False, default=tagad_utc)
    atgriesanas_laiks = db.Column(db.DateTime(timezone=True))

    eksemplars = db.relationship("InstrumentaEksemplars", back_populates="izsniegsanas")
    darbinieks = db.relationship("Darbinieks", back_populates="izsniegsanas")

    __table_args__ = (
        CheckConstraint(
            "atgriesanas_laiks IS NULL OR atgriesanas_laiks >= panemsanas_laiks",
            name="atgriesana_pec_panemsanas",
        ),
        Index(
            "viena_aktiva_izsniegsana", "eksemplara_id", unique=True,
            sqlite_where=text("atgriesanas_laiks IS NULL"),
            postgresql_where=text("atgriesanas_laiks IS NULL"),
        ),
    )
