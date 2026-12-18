"""Pieteikšanās, lomu pārbaudes un privāta kontu izveide terminālī."""

from functools import wraps

import click
from flask import Blueprint, abort, redirect, render_template, request, session, url_for
from flask_login import LoginManager, current_user, login_required, login_user, logout_user
from flask_wtf.csrf import CSRFError, CSRFProtect
from sqlalchemy.exc import IntegrityError

from datubaze import Darbinieks, db

autentifikacija = Blueprint("autentifikacija", __name__)
pieteiksanas_parvaldnieks = LoginManager()
csrf = CSRFProtect()


@pieteiksanas_parvaldnieks.user_loader
def ieladet_darbinieku(identifikators):
    try:
        return db.session.get(Darbinieks, int(identifikators))
    except (ValueError, TypeError):
        return None


def tikai_administratoram(darbiba):
    @wraps(darbiba)
    @login_required
    def parbaudit_tiesibas(*args, **kwargs):
        if not current_user.ir_administrators:
            abort(403)
        return darbiba(*args, **kwargs)
    return parbaudit_tiesibas


@autentifikacija.route("/pieteikties", methods=["GET", "POST"])
def pieteikties():
    if current_user.is_authenticated:
        return redirect(url_for("autentifikacija.mans_konts"))
    kluda = None
    if request.method == "POST":
        lietotajvards = request.form.get("lietotajvards", "").strip().casefold()
        parole = request.form.get("parole", "")
        darbinieks = None
        if 3 <= len(lietotajvards) <= 80:
            darbinieks = db.session.scalar(db.select(Darbinieks).where(
                Darbinieks.lietotajvards == lietotajvards
            ))
        if darbinieks is not None and darbinieks.parbaudit_paroli(parole):
            session.clear()
            login_user(darbinieks, remember=False)
            session.permanent = True
            return redirect(url_for("autentifikacija.mans_konts"))
        kluda = "Nepareizs lietotājvārds vai parole."
    return render_template("pieteikties.html", kluda=kluda), 401 if kluda else 200


@autentifikacija.post("/iziet")
@login_required
def iziet():
    logout_user()
    session.clear()
    return redirect(url_for("sakumlapa"))


@autentifikacija.get("/mans-konts")
@login_required
def mans_konts():
    return render_template("konts.html")


@autentifikacija.get("/parvaldiba")
@tikai_administratoram
def parvaldiba():
    return render_template("parvaldiba.html")


def pieslegt_autentifikaciju(app):
    pieteiksanas_parvaldnieks.init_app(app)
    pieteiksanas_parvaldnieks.login_view = "autentifikacija.pieteikties"
    pieteiksanas_parvaldnieks.login_message = "Lai atvērtu šo sadaļu, piesakies savā kontā."
    pieteiksanas_parvaldnieks.session_protection = "strong"
    csrf.init_app(app)
    app.register_blueprint(autentifikacija)

    @app.errorhandler(CSRFError)
    def formas_kluda(_kluda):
        return render_template("kluda.html", pazinojums=(
            "Forma ir novecojusi vai nav derīga. Pārlādē lapu un mēģini vēlreiz."
        )), 400

    @app.errorhandler(403)
    def piekluve_liegta(_kluda):
        return render_template("kluda.html", pazinojums="Šai sadaļai tev nav piekļuves."), 403

    @app.after_request
    def neglabat_privatas_atbildes(atbilde):
        atbilde.headers["Cache-Control"] = "no-store"
        atbilde.headers["X-Content-Type-Options"] = "nosniff"
        atbilde.headers["X-Frame-Options"] = "DENY"
        return atbilde

    @app.cli.command("izveidot-kontu")
    @click.option("--administrators", is_flag=True, help="Piešķir administratora tiesības.")
    def izveidot_kontu(administrators):
        """Kontu ievada privāti terminālī; parole netiek rādīta vai ierakstīta kodā."""
        db.create_all()
        lietotajvards = click.prompt("Lietotājvārds").strip().casefold()
        atlautie_simboli = all(simbols.isalnum() or simbols in "._-" for simbols in lietotajvards)
        if not 3 <= len(lietotajvards) <= 80 or not atlautie_simboli:
            raise click.ClickException("Lietotājvārdam vajag 3–80 burtus, ciparus vai simbolus . _ -")
        if db.session.scalar(db.select(Darbinieks.id).where(Darbinieks.lietotajvards == lietotajvards)):
            raise click.ClickException("Šāds lietotājvārds jau pastāv.")
        vards = click.prompt("Redzamais vārds (izdomāts demonstrācijas vārds)").strip()
        if not 2 <= len(vards) <= 120:
            raise click.ClickException("Redzamajam vārdam vajag 2–120 rakstzīmes.")
        parole = click.prompt("Parole (12–128 rakstzīmes)", hide_input=True, confirmation_prompt=True)
        darbinieks = Darbinieks(
            lietotajvards=lietotajvards,
            vards=vards,
            ir_administrators=administrators,
        )
        try:
            darbinieks.iestatit_paroli(parole)
        except ValueError as kluda:
            raise click.ClickException(str(kluda)) from kluda
        db.session.add(darbinieks)
        try:
            db.session.commit()
        except IntegrityError:
            db.session.rollback()
            raise click.ClickException("Kontu neizdevās izveidot: lietotājvārds jau pastāv.") from None
        click.echo("Administratora konts ir izveidots." if administrators else "Darbinieka konts ir izveidots.")
