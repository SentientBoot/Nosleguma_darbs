"""Instrumentu meklēšana pēc datu nolasīšanas no SQL datubāzes."""

import unicodedata

from sqlalchemy.orm import selectinload

from datubaze import InstrumentaVeids, db


def normalizet_tekstu(teksts):
    """Piemēram, LĪMEŅRĀDIS un limenradis iegūst vienādu meklēšanas formu."""
    sadalits = unicodedata.normalize("NFKD", teksts.casefold())
    return "".join(simbols for simbols in sadalits if not unicodedata.combining(simbols))


def iegut_kategorijas():
    vaicajums = db.select(InstrumentaVeids.kategorija).distinct().order_by(
        InstrumentaVeids.kategorija
    )
    return db.session.scalars(vaicajums).all()


def meklet_instrumentu_veidus(fraze="", kategorija=""):
    vaicajums = db.select(InstrumentaVeids).options(
        selectinload(InstrumentaVeids.eksemplari)
    ).order_by(InstrumentaVeids.nosaukums, InstrumentaVeids.modelis, InstrumentaVeids.id)
    if kategorija:
        vaicajums = vaicajums.where(InstrumentaVeids.kategorija == kategorija)

    vardi = normalizet_tekstu(fraze).split()
    rezultati = []
    for veids in db.session.scalars(vaicajums):
        lauki = [veids.nosaukums, veids.razotajs, veids.modelis, veids.kategorija, veids.apraksts]
        lauki.extend(eksemplars.inventara_numurs for eksemplars in veids.eksemplari)
        meklejamais_teksts = normalizet_tekstu(" ".join(lauki))
        if all(vards in meklejamais_teksts for vards in vardi):
            rezultati.append(veids)
    return rezultati
