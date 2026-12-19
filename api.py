"""Trīs publiskas datu nolasīšanas darbības MCPCore MCP rīkiem."""

import re

from flask import Blueprint, jsonify, request
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import selectinload

from aprite import aprekinat_pieejamibu, iegut_aktivas_izsniegsanas
from datubaze import InstrumentaEksemplars, InstrumentaVeids, db
from meklesana import meklet_instrumentu_veidus
from openapi import izveidot_openapi_aprakstu


api_lapas = Blueprint("api", __name__)


def kluda(pazinojums, statuss=400):
    return jsonify(kluda=pazinojums), statuss


def parametru_kluda(atlautie):
    if set(request.args) - set(atlautie):
        return kluda("Norādīts neatbalstīts vaicājuma parametrs.")
    if any(len(request.args.getlist(atslega)) != 1 for atslega in request.args):
        return kluda("Katru vaicājuma parametru drīkst norādīt tikai vienu reizi.")
    return None


def publisks_veids(veids):
    # Laukus uzskaitām apzināti; ORM objektus pilnībā neserializējam.
    return {
        "id": veids.id,
        "nosaukums": veids.nosaukums,
        "razotajs": veids.razotajs,
        "modelis": veids.modelis,
        "kategorija": veids.kategorija,
    }


@api_lapas.errorhandler(SQLAlchemyError)
def datubazes_kluda(_kluda):
    db.session.rollback()
    return kluda("Dati pašlaik nav pieejami. Mēģini vēlreiz vēlāk.", 503)


@api_lapas.get("/api/instrumenti")
def meklet_instrumentus():
    nederigs = parametru_kluda({"fraze", "tikai_brivie", "limits"})
    if nederigs is not None:
        return nederigs
    fraze = request.args.get("fraze", "").strip()
    if len(fraze) > 200 or "\x00" in fraze:
        return kluda("Meklēšanas frāzei atļautas līdz 200 rakstzīmēm bez nederīgiem simboliem.")
    brivie = request.args.get("tikai_brivie", "false").casefold()
    if brivie not in ("true", "false"):
        return kluda("Parametram tikai_brivie jābūt true vai false.")
    limits = request.args.get("limits", "20")
    if not re.fullmatch(r"[0-9]{1,2}", limits) or not 1 <= int(limits) <= 50:
        return kluda("Rezultātu limitam jābūt veselam skaitlim no 1 līdz 50.")
    limits = int(limits)
    veidi = meklet_instrumentu_veidus(fraze)
    aktivas = iegut_aktivas_izsniegsanas()
    pieejamiba = aprekinat_pieejamibu(veidi, aktivas)
    if brivie == "true":
        veidi = [veids for veids in veidi if pieejamiba[veids.id]["brivi"] > 0]
    instrumenti = [
        {**publisks_veids(veids), "pieejamiba": pieejamiba[veids.id]}
        for veids in veidi[:limits]
    ]
    return jsonify(
        atrasts=bool(veidi),
        pazinojums="Atbilstoši instrumenti ir atrasti." if veidi else "Atbilstoši instrumenti nav atrasti.",
        veidu_skaits=len(veidi), atgriezti=len(instrumenti),
        limits=limits, instrumenti=instrumenti,
    )


@api_lapas.get("/api/instrumenti/<veida_id>/pieejamiba")
def instrumenta_pieejamiba(veida_id):
    nederigs = parametru_kluda(set())
    if nederigs is not None:
        return nederigs
    if not re.fullmatch(r"[0-9]{1,10}", veida_id) or not 1 <= int(veida_id) <= 2_147_483_647:
        return kluda("Instrumenta veida ID jābūt veselam skaitlim no 1 līdz 2147483647.")
    veids = db.session.scalar(db.select(InstrumentaVeids).where(
        InstrumentaVeids.id == int(veida_id)
    ).options(selectinload(InstrumentaVeids.eksemplari)))
    if veids is None:
        return jsonify(
            atrasts=False, pazinojums="Instrumenta veids nav atrasts.",
            instruments=None, pieejamiba=None, eksemplari=[],
        )
    aktivas = iegut_aktivas_izsniegsanas()
    return jsonify(
        atrasts=True, pazinojums="Instrumenta pieejamība ir nolasīta.",
        instruments=publisks_veids(veids),
        pieejamiba=aprekinat_pieejamibu([veids], aktivas)[veids.id],
        eksemplari=[{
            "inventara_numurs": eksemplars.inventara_numurs,
            "statuss": "aiznemts" if eksemplars.id in aktivas else "pieejams",
        } for eksemplars in veids.eksemplari],
    )


@api_lapas.get("/api/eksemplari/<inventara_numurs>/lietotajs")
def eksemplara_lietotajs(inventara_numurs):
    nederigs = parametru_kluda(set())
    if nederigs is not None:
        return nederigs
    inventara_numurs = inventara_numurs.strip().upper()
    if not re.fullmatch(r"[A-Z0-9][A-Z0-9-]{2,39}", inventara_numurs):
        return kluda("Inventāra numuram vajag 3–40 rakstzīmes: burtus A–Z, ciparus vai defisi; sākumā burtu vai ciparu.")
    eksemplars = db.session.scalar(db.select(InstrumentaEksemplars).where(
        InstrumentaEksemplars.inventara_numurs == inventara_numurs
    ))
    if eksemplars is None:
        return jsonify(
            atrasts=False, pazinojums="Instrumenta eksemplārs nav atrasts.",
            eksemplars=None, statuss=None, darbinieks=None,
        )
    aktiva = iegut_aktivas_izsniegsanas().get(eksemplars.id)
    return jsonify(
        atrasts=True,
        pazinojums="Eksemplārs pašlaik ir aizņemts." if aktiva else "Eksemplārs pašlaik ir brīvs; tam nav lietotāja.",
        eksemplars={"inventara_numurs": eksemplars.inventara_numurs, "instruments": publisks_veids(eksemplars.veids)},
        statuss="aiznemts" if aktiva else "pieejams",
        darbinieks=aktiva["darbinieka_vards"] if aktiva else None,
    )


@api_lapas.get("/openapi.json")
def openapi_apraksts():
    return jsonify(izveidot_openapi_aprakstu(request.url_root.rstrip("/")))
