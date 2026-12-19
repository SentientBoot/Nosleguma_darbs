"""Instrumentu ilustrāciju un kategoriju nosaukumu izvēle lietotnes skatam."""

import unicodedata


KATEGORIJU_NOSAUKUMI = {
    "Urbšana": "Urbjmašīnas un perforatori",
    "Slīpēšana": "Slīpmašīnas",
    "Zāģēšana": "Zāģi",
    "Mērīšana": "Līmeņrāži un mērīšana",
    "Montāža": "Montāžas instrumenti",
    "Rokas zāģis": "Rokas zāģi",
}


def instrumenta_attels(veids):
    teksts = "".join(
        z for z in unicodedata.normalize("NFKD", veids.nosaukums.casefold())
        if not unicodedata.combining(z)
    )
    for fragments, fails in (
        ("perfor", "perforators"),
        ("slip", "slipmasina"),
        ("figur", "figurzagis"),
        ("limen", "limenradis"),
        ("karsta", "karsta-gaisa-pistole"),
        ("rokas zag", "rokas-zagis"),
        ("urb", "urbjmasina"),
        ("skruv", "urbjmasina"),
    ):
        if fragments in teksts:
            return "atteli/" + fails + ".webp"
    return None


def kategorijas_nosaukums(kategorija):
    return KATEGORIJU_NOSAUKUMI.get(kategorija, kategorija)
