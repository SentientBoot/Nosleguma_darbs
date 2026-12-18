"""Izdomāti mācību dati bez kontiem un piekļuves informācijas."""

from datubaze import InstrumentaEksemplars, InstrumentaVeids, db

SAKUMDATI = (
    {
        "nosaukums": "Akumulatora urbjmašīna",
        "razotajs": "Paraugs",
        "modelis": "URB-18",
        "kategorija": "Urbšana",
        "apraksts": "Izdomāta urbjmašīna mācību demonstrācijai.",
        "eksemplari": ("URB-001", "URB-002", "URB-003"),
    },
    {
        "nosaukums": "Perforators",
        "razotajs": "Paraugs",
        "modelis": "PER-800",
        "kategorija": "Urbšana",
        "apraksts": "Izdomāts perforators mācību demonstrācijai.",
        "eksemplari": ("PER-001", "PER-002", "PER-003"),
    },
    {
        "nosaukums": "Leņķa slīpmašīna",
        "razotajs": "Paraugs",
        "modelis": "SLI-125",
        "kategorija": "Slīpēšana",
        "apraksts": "Izdomāta slīpmašīna mācību demonstrācijai.",
        "eksemplari": ("SLI-001", "SLI-002", "SLI-003"),
    },
    {
        "nosaukums": "Figūrzāģis",
        "razotajs": "Paraugs",
        "modelis": "ZAG-500",
        "kategorija": "Zāģēšana",
        "apraksts": "Izdomāts figūrzāģis mācību demonstrācijai.",
        "eksemplari": ("ZAG-001", "ZAG-002"),
    },
    {
        "nosaukums": "Lāzera līmeņrādis",
        "razotajs": "Paraugs",
        "modelis": "MER-20",
        "kategorija": "Mērīšana",
        "apraksts": "Izdomāts līmeņrādis mācību demonstrācijai.",
        "eksemplari": ("MER-001", "MER-002"),
    },
    {
        "nosaukums": "Karstā gaisa pistole",
        "razotajs": "Paraugs",
        "modelis": "KAR-1500",
        "kategorija": "Montāža",
        "apraksts": "Izdomāta karstā gaisa pistole mācību demonstrācijai.",
        "eksemplari": ("KAR-001", "KAR-002"),
    },
)


def ievietot_sakumdatus():
    """Aizpilda tikai tukšu datubāzi; esošos ierakstus nemaina."""
    ir_veidi = db.session.scalar(db.select(InstrumentaVeids.id).limit(1)) is not None
    ir_eksemplari = db.session.scalar(db.select(InstrumentaEksemplars.id).limit(1)) is not None
    if ir_veidi or ir_eksemplari:
        return False

    try:
        for dati in SAKUMDATI:
            lauki = {nosaukums: vertiba for nosaukums, vertiba in dati.items()
                     if nosaukums != "eksemplari"}
            veids = InstrumentaVeids(**lauki)
            db.session.add(veids)
            for inventara_numurs in dati["eksemplari"]:
                db.session.add(InstrumentaEksemplars(
                    inventara_numurs=inventara_numurs,
                    veids=veids,
                ))
        db.session.commit()
    except Exception:
        db.session.rollback()
        raise
    return True
