"""Instrumentu aprites sistēmas sākuma lapa."""

import click
from flask import Flask
from sqlalchemy import inspect

from datubaze import InstrumentaEksemplars, InstrumentaVeids, db
from sakumdati import ievietot_sakumdatus

app = Flask(__name__)
app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///instrumenti.db"
db.init_app(app)


@app.cli.command("sagatavot-datubazi")
def sagatavot_datubazi():
    """Izveido trūkstošās tabulas un sākumdatus tukšā datubāzē."""
    db.create_all()
    if ievietot_sakumdatus():
        click.echo("Izveidotas tabulas un ievietoti 6 veidi ar 15 instrumentu eksemplāriem.")
    else:
        click.echo("Tabulas ir sagatavotas. Esošie dati nav mainīti.")


@app.cli.command("datubazes-statuss")
def datubazes_statuss():
    """Parāda tabulu ierakstu skaitu un saistītu datu piemēru."""
    tabulas = set(inspect(db.engine).get_table_names())
    if not {"instrumentu_veidi", "instrumentu_eksemplari"}.issubset(tabulas):
        raise click.ClickException("Vispirms izpildi komandu sagatavot-datubazi.")

    veidu_skaits = db.session.scalar(db.select(db.func.count(InstrumentaVeids.id)))
    eksemplaru_skaits = db.session.scalar(db.select(db.func.count(InstrumentaEksemplars.id)))
    click.echo(f"Instrumentu veidi: {veidu_skaits}")
    click.echo(f"Fiziskie eksemplāri: {eksemplaru_skaits}")

    eksemplars = db.session.scalar(db.select(InstrumentaEksemplars).order_by(
        InstrumentaEksemplars.inventara_numurs
    ).limit(1))
    if eksemplars is not None:
        click.echo(f"Saistības piemērs: {eksemplars.inventara_numurs} — {eksemplars.veids.nosaukums}")


@app.get("/")
def sakumlapa():
    return """<!doctype html>
<html lang="lv">
<head>
    <meta charset="utf-8">
    <meta name="viewport" content="width=device-width, initial-scale=1">
    <title>Instrumentu aprites uzskaites sistēma</title>
</head>
<body>
    <h1>Instrumentu aprites uzskaites sistēma</h1>
    <p>Lietotnes pamats darbojas.</p>
</body>
</html>"""


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000, debug=False)
