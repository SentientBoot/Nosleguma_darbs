"""Administratora formas un servera ievades pārbaudes instrumentu datiem."""

import re

from flask import Blueprint, abort, flash, redirect, render_template, request, url_for
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import selectinload

from autentifikacija import tikai_administratoram
from datubaze import InstrumentaEksemplars, InstrumentaVeids, db

parvaldibas_lapas = Blueprint("parvaldiba", __name__)

VEIDA_LAUKI = (
    ("nosaukums", "Nosaukums", 120),
    ("razotajs", "Ražotājs", 80),
    ("modelis", "Modelis", 100),
    ("kategorija", "Kategorija", 80),
)
APRAKSTA_GARUMS = 2000


def iegut_veidu(veida_id):
    if not 1 <= veida_id <= 2_147_483_647:
        abort(404)
    return db.get_or_404(InstrumentaVeids, veida_id)


def parbaudit_veida_laukus(forma):
    lauki = {nosaukums: forma.get(nosaukums, "").strip()
             for nosaukums, _virsraksts, _limits in VEIDA_LAUKI}
    lauki["apraksts"] = forma.get("apraksts", "").strip()
    kludas = {}
    for nosaukums, virsraksts, limits in VEIDA_LAUKI:
        if not lauki[nosaukums]:
            kludas[nosaukums] = f"{virsraksts} ir obligāts lauks."
        elif len(lauki[nosaukums]) > limits:
            kludas[nosaukums] = f"{virsraksts}: atļautas ne vairāk kā {limits} rakstzīmes."
        elif "\x00" in lauki[nosaukums]:
            kludas[nosaukums] = f"{virsraksts}: tekstā ir nederīgs simbols."
    if len(lauki["apraksts"]) > APRAKSTA_GARUMS:
        kludas["apraksts"] = f"Apraksts nedrīkst pārsniegt {APRAKSTA_GARUMS} rakstzīmes."
    elif "\x00" in lauki["apraksts"]:
        kludas["apraksts"] = "Aprakstā ir nederīgs simbols."
    return lauki, kludas


def paradit_veida_formu(lauki, kludas, virsraksts, atpakal):
    return render_template(
        "veida_forma.html", lauki=lauki, kludas=kludas, virsraksts=virsraksts,
        atpakal=atpakal, teksta_lauki=VEIDA_LAUKI, apraksta_garums=APRAKSTA_GARUMS,
    ), 400 if kludas else 200


@parvaldibas_lapas.get("/parvaldiba")
@tikai_administratoram
def sakums():
    veidi = db.session.scalars(db.select(InstrumentaVeids).options(
        selectinload(InstrumentaVeids.eksemplari)
    ).order_by(InstrumentaVeids.nosaukums, InstrumentaVeids.modelis)).all()
    return render_template("parvaldiba.html", veidi=veidi)


@parvaldibas_lapas.route("/parvaldiba/veidi/jauns", methods=["GET", "POST"])
@tikai_administratoram
def jauns_veids():
    lauki = {nosaukums: "" for nosaukums, _virsraksts, _limits in VEIDA_LAUKI}
    lauki["apraksts"] = ""
    kludas = {}
    if request.method == "POST":
        lauki, kludas = parbaudit_veida_laukus(request.form)
        if not kludas:
            veids = InstrumentaVeids(**lauki)
            db.session.add(veids)
            db.session.commit()
            flash("Instrumenta veids ir pievienots. Tagad tam vari pievienot fizisku eksemplāru.")
            return redirect(url_for("instrumenta_skats", veida_id=veids.id))
    return paradit_veida_formu(
        lauki, kludas, "Pievienot instrumenta veidu", url_for("parvaldiba.sakums")
    )


@parvaldibas_lapas.route("/parvaldiba/veidi/<int:veida_id>/labot", methods=["GET", "POST"])
@tikai_administratoram
def labot_veidu(veida_id):
    veids = iegut_veidu(veida_id)
    lauki = {nosaukums: getattr(veids, nosaukums) for nosaukums, _virsraksts, _limits in VEIDA_LAUKI}
    lauki["apraksts"] = veids.apraksts
    kludas = {}
    if request.method == "POST":
        lauki, kludas = parbaudit_veida_laukus(request.form)
        if not kludas:
            for nosaukums, vertiba in lauki.items():
                setattr(veids, nosaukums, vertiba)
            db.session.commit()
            flash("Instrumenta veida izmaiņas ir saglabātas.")
            return redirect(url_for("instrumenta_skats", veida_id=veids.id))
    return paradit_veida_formu(
        lauki, kludas, "Labot instrumenta veidu", url_for("instrumenta_skats", veida_id=veids.id)
    )


@parvaldibas_lapas.route("/parvaldiba/veidi/<int:veida_id>/eksemplari/jauns", methods=["GET", "POST"])
@tikai_administratoram
def pievienot_eksemplaru(veida_id):
    veids = iegut_veidu(veida_id)
    inventara_numurs = ""
    kluda = None
    if request.method == "POST":
        inventara_numurs = request.form.get("inventara_numurs", "").strip().upper()
        if not re.fullmatch(r"[A-Z0-9][A-Z0-9-]{2,39}", inventara_numurs):
            kluda = "Inventāra numuram vajag 3–40 rakstzīmes: burtus A–Z, ciparus vai defisi. Pirmais simbols ir burts vai cipars."
        elif db.session.scalar(db.select(InstrumentaEksemplars.id).where(
            InstrumentaEksemplars.inventara_numurs == inventara_numurs
        )) is not None:
            kluda = "Šāds inventāra numurs jau pastāv. Izvēlies citu numuru."
        else:
            db.session.add(InstrumentaEksemplars(
                inventara_numurs=inventara_numurs, veida_id=veids.id,
            ))
            try:
                db.session.commit()
            except IntegrityError:
                db.session.rollback()
                kluda = "Šāds inventāra numurs jau pastāv. Izvēlies citu numuru."
            else:
                flash("Fiziskais eksemplārs ir pievienots.")
                return redirect(url_for("instrumenta_skats", veida_id=veids.id))
    return render_template(
        "eksemplara_forma.html", veids=veids, inventara_numurs=inventara_numurs, kluda=kluda,
    ), 400 if kluda else 200
