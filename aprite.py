"""Instrumentu pieejamība, izsniegšana un atgriešana."""

from flask import Blueprint, abort, flash, redirect, render_template, request, url_for
from flask_login import current_user, login_required
from sqlalchemy import update
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import joinedload

from datubaze import Darbinieks, InstrumentaEksemplars, Izsniegsana, db, tagad_utc

aprites_lapas = Blueprint("aprite", __name__)


def iegut_aktivas_izsniegsanas():
    # No darbinieka tabulas nolasām tikai publiski parādāmo vārdu.
    vaicajums = db.select(Izsniegsana, Darbinieks.vards).select_from(Izsniegsana).join(
        Darbinieks, Izsniegsana.darbinieka_id == Darbinieks.id
    ).where(Izsniegsana.atgriesanas_laiks.is_(None))
    return {
        izsniegsana.eksemplara_id: {
            "izsniegsanas_id": izsniegsana.id,
            "darbinieka_id": izsniegsana.darbinieka_id,
            "darbinieka_vards": vards,
        }
        for izsniegsana, vards in db.session.execute(vaicajums)
    }


def aprekinat_pieejamibu(veidi, aktivas):
    rezultats = {}
    for veids in veidi:
        kopa = len(veids.eksemplari)
        brivi = sum(eksemplars.id not in aktivas for eksemplars in veids.eksemplari)
        rezultats[veids.id] = {"kopa": kopa, "brivi": brivi, "aiznemti": kopa - brivi}
    return rezultats


def iegut_ierakstu(modelis, identifikators):
    if not 1 <= identifikators <= 2_147_483_647:
        abort(404)
    return db.get_or_404(modelis, identifikators)


def pec_darbibas(veida_id):
    # Atgriešanās mērķis ir mūsu maršruts, nevis lietotāja iesniegta URL adrese.
    if request.form.get("atpakal") == "sakumlapa":
        atlase = {}
        if request.form.get("q"):
            atlase["q"] = request.form["q"][:200]
        if request.form.get("kategorija"):
            atlase["kategorija"] = request.form["kategorija"][:80]
        if request.form.get("tikai_brivie") == "1":
            atlase["tikai_brivie"] = "1"
        return redirect(url_for("sakumlapa", **atlase))
    return redirect(url_for("instrumenta_skats", veida_id=veida_id))


@aprites_lapas.post("/eksemplari/<int:eksemplara_id>/panemt")
@login_required
def panemt(eksemplara_id):
    eksemplars = iegut_ierakstu(InstrumentaEksemplars, eksemplara_id)
    veida_id = eksemplars.veida_id
    inventara_numurs = eksemplars.inventara_numurs
    db.session.add(Izsniegsana(
        eksemplara_id=eksemplars.id,
        darbinieka_id=current_user.id,
    ))
    try:
        db.session.commit()
    except IntegrityError:
        db.session.rollback()
        flash("Šo eksemplāru nevar izsniegt. Iespējams, tas jau ir aizņemts. Pārlādē lapu.")
    else:
        flash(f"Instruments {inventara_numurs} ir paņemts lietošanā.")
    return pec_darbibas(veida_id)


@aprites_lapas.post("/izsniegsanas/<int:izsniegsanas_id>/atgriezt")
@login_required
def atgriezt(izsniegsanas_id):
    izsniegsana = iegut_ierakstu(Izsniegsana, izsniegsanas_id)
    if izsniegsana.darbinieka_id != current_user.id:
        abort(403)
    veida_id = izsniegsana.eksemplars.veida_id
    inventara_numurs = izsniegsana.eksemplars.inventara_numurs
    izmainas = db.session.execute(update(Izsniegsana).where(
        Izsniegsana.id == izsniegsana.id,
        Izsniegsana.darbinieka_id == current_user.id,
        Izsniegsana.atgriesanas_laiks.is_(None),
    ).values(atgriesanas_laiks=tagad_utc()))
    if izmainas.rowcount == 1:
        db.session.commit()
        flash(f"Instruments {inventara_numurs} ir atgriezts.")
    else:
        db.session.rollback()
        flash("Šī izsniegšana jau ir atgriezta. Pārlādē lapu.")
    return pec_darbibas(veida_id)


@aprites_lapas.get("/mani-instrumenti")
@login_required
def mani_instrumenti():
    vaicajums = db.select(Izsniegsana).where(
        Izsniegsana.darbinieka_id == current_user.id,
        Izsniegsana.atgriesanas_laiks.is_(None),
    ).options(
        joinedload(Izsniegsana.eksemplars).joinedload(InstrumentaEksemplars.veids)
    ).order_by(Izsniegsana.panemsanas_laiks, Izsniegsana.id)
    return render_template("mani_instrumenti.html", izsniegsanas=db.session.scalars(vaicajums).all())
