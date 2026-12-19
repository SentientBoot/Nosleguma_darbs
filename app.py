"""Instrumentu aprites sistēmas lietotne un datubāzes komandas."""

import click
from flask import Flask, abort, jsonify, render_template, request
from flask_login import current_user
from sqlalchemy import inspect, text
from sqlalchemy.exc import SQLAlchemyError

from api import api_lapas
from aprite import aprekinat_pieejamibu, aprites_lapas, iegut_aktivas_izsniegsanas
from autentifikacija import pieslegt_autentifikaciju
from datubaze import InstrumentaEksemplars, InstrumentaVeids, db
from iestatijumi import datubazes_savienojums, ieladet_iestatijumus
from meklesana import iegut_kategorijas, meklet_instrumentu_veidus
from noformejums import instrumenta_attels, kategorijas_nosaukums
from parvaldiba import parvaldibas_lapas
from sakumdati import ievietot_sakumdatus

def create_app(papildu_iestatijumi=None):
    """Izveido lietotni; pārbaudēs var padot atsevišķu pagaidu datubāzi."""
    app = Flask(__name__)
    app.config.update(ieladet_iestatijumus())
    if papildu_iestatijumi:
        app.config.update(papildu_iestatijumi)
    if len(app.config.get("SECRET_KEY") or "") < 32:
        if app.config["PUBLISKA_VIDE"]:
            raise RuntimeError("Servera iestatījumos jānorāda SECRET_KEY ar vismaz 32 rakstzīmēm.")
        raise RuntimeError("Nav derīgas sesiju atslēgas. Vispirms palaid: python iestatijumi.py")
    adrese, opcijas = datubazes_savienojums(app.config["SQLALCHEMY_DATABASE_URI"])
    if app.config["PUBLISKA_VIDE"] and adrese.get_backend_name() != "postgresql":
        raise RuntimeError("Publiskajā vidē DATABASE_URL jānorāda uz PostgreSQL; SQLite nav atļauts.")
    app.config["SQLALCHEMY_DATABASE_URI"] = adrese
    app.config["SQLALCHEMY_ENGINE_OPTIONS"] = {**opcijas, **(app.config.get("SQLALCHEMY_ENGINE_OPTIONS") or {})}
    db.init_app(app)
    pieslegt_autentifikaciju(app)
    app.register_blueprint(aprites_lapas)
    app.register_blueprint(parvaldibas_lapas)
    app.register_blueprint(api_lapas)
    app.jinja_env.filters["instrumenta_attels"] = instrumenta_attels
    app.jinja_env.filters["kategorijas_nosaukums"] = kategorijas_nosaukums

    @app.get("/prezentacija")
    def prezentacija():
        return render_template("prezentacija.html")

    @app.get("/health")
    def veselibas_parbaude():
        try:
            tabulas = set(inspect(db.engine).get_table_names())
            vajadzigas = {"instrumentu_veidi", "instrumentu_eksemplari", "darbinieki", "izsniegsanas"}
            if not vajadzigas.issubset(tabulas):
                return jsonify(status="not_ready"), 503
            db.session.execute(text("SELECT 1"))
        except SQLAlchemyError:
            db.session.rollback()
            return jsonify(status="unavailable"), 503
        return jsonify(status="ok")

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
        fraze = request.args.get("q", "").strip()
        kategorija = request.args.get("kategorija", "").strip()
        tikai_brivie = request.args.get("tikai_brivie") == "1"
        kategorijas = iegut_kategorijas()
        kluda = None
        if len(fraze) > 200:
            kluda = "Meklēšanas frāze nedrīkst pārsniegt 200 rakstzīmes."
        elif len(kategorija) > 80 or (kategorija and kategorija not in kategorijas):
            kluda = "Izvēlētā kategorija nav atrasta. Izvēlies kategoriju no saraksta."
        visi_veidi = meklet_instrumentu_veidus("")
        veidi = [] if kluda else (
            meklet_instrumentu_veidus(fraze, kategorija) if fraze or kategorija else visi_veidi
        )
        aktivas = iegut_aktivas_izsniegsanas()
        pieejamiba = aprekinat_pieejamibu(visi_veidi, aktivas)
        if tikai_brivie:
            veidi = [veids for veids in veidi if pieejamiba[veids.id]["brivi"] > 0]
        mani_pie_veida = {
            veids.id: sum(
                current_user.is_authenticated and aktivas.get(eksemplars.id, {}).get("darbinieka_id") == current_user.id
                for eksemplars in veids.eksemplari
            ) for veids in visi_veidi
        }
        kopsavilkums = {
            "veidi": len(visi_veidi),
            "brivi": sum(skaits["brivi"] for skaits in pieejamiba.values()),
            "aiznemti": sum(skaits["aiznemti"] for skaits in pieejamiba.values()),
            "mani": sum(mani_pie_veida.values()),
        }
        kategoriju_bloki = []
        for kategorijas_vards in kategorijas:
            kategorijas_veidi = [veids for veids in visi_veidi if veids.kategorija == kategorijas_vards]
            kategoriju_bloki.append({
                "nosaukums": kategorijas_vards,
                "veidu_skaits": len(kategorijas_veidi),
                "attels": instrumenta_attels(kategorijas_veidi[0]) if kategorijas_veidi else None,
            })
        return render_template(
            "sakumlapa.html",
            veidi=veidi,
            eksemplaru_skaits=sum(len(veids.eksemplari) for veids in veidi),
            fraze=fraze,
            atlasita_kategorija=kategorija,
            kategorijas=kategorijas,
            pieejamiba=pieejamiba,
            tikai_brivie=tikai_brivie,
            kluda=kluda,
            aktivas=aktivas,
            kopsavilkums=kopsavilkums,
            mani_pie_veida=mani_pie_veida,
            kategoriju_bloki=kategoriju_bloki,
        ), 400 if kluda else 200

    @app.get("/instrumenti/<int:veida_id>")
    def instrumenta_skats(veida_id):
        if not 1 <= veida_id <= 2_147_483_647:
            abort(404)
        veids = db.get_or_404(InstrumentaVeids, veida_id)
        aktivas = iegut_aktivas_izsniegsanas()
        return render_template(
            "instruments.html", veids=veids, aktivas=aktivas,
            pieejamiba=aprekinat_pieejamibu([veids], aktivas)[veids.id],
        )

    @app.errorhandler(404)
    def nav_atrasts(_kluda):
        return render_template(
            "kluda.html", pazinojums="Pieprasītā lapa vai instruments nav atrasts."
        ), 404

    return app


if __name__ == "__main__":
    create_app().run(host="127.0.0.1", port=5000, debug=False)
