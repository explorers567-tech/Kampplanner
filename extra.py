"""Extra beheerpagina's: subcommissies, vrijplannen en minimum per speltak."""
import re

from flask import abort, flash, redirect, render_template, request, url_for

import db


def registreer(app, admin_vereist):

    def rolopties():
        opties = dict(db.haal_rolopties())
        opties.pop("#", None)
        opties.pop("?", None)
        return opties

    def schoon(titel):
        return re.split(r"\s{2,}", (titel or "").strip())[0]

    # ---------- subcommissies ----------
    @app.route("/admin/subcommissies", methods=["GET", "POST"])
    @admin_vereist
    def admin_subcommissies():
        opties = rolopties()
        if request.method == "POST":
            actie = request.form.get("actie")
            if actie == "toevoegen":
                naam = request.form.get("naam", "").strip()[:60]
                code = request.form.get("rol_code", "")
                if not naam:
                    flash("Vul een naam in.", "danger")
                elif code not in opties:
                    flash("Kies een rolcode voor de subcommissie.", "danger")
                else:
                    try:
                        db.maak_subcommissie(naam, code)
                        flash(f"{naam} is toegevoegd. Vink hieronder de leden aan en klik op Opslaan.", "success")
                    except ValueError as fout:
                        flash(str(fout), "danger")
            elif actie in ("opslaan", "verwijderen"):
                sub_id = request.form.get("sub_id", "")
                if not sub_id.isdigit():
                    abort(400)
                sub_id = int(sub_id)
                if actie == "verwijderen":
                    db.verwijder_subcommissie(sub_id)
                    flash("Subcommissie verwijderd.", "success")
                else:
                    naam = request.form.get("naam", "").strip()[:60]
                    code = request.form.get("rol_code", "")
                    if not naam or code not in opties:
                        flash("Geef een naam en kies een rolcode.", "danger")
                    else:
                        geldig = db.haal_persoon_ids()
                        leden = [int(x) for x in request.form.getlist("lid")
                                 if x.isdigit() and int(x) in geldig]
                        try:
                            db.sla_subcommissie_op(sub_id, naam, code, leden)
                            flash("Subcommissie opgeslagen.", "success")
                        except ValueError as fout:
                            flash(str(fout), "danger")
            else:
                abort(400)
            return redirect(url_for("admin_subcommissies"))
        subs, personen = db.haal_subcommissies()
        return render_template("subcommissies.html", subs=subs, personen=personen, opties=opties)

    # ---------- vrijplannen: welke subcommissie is bij welk slot vrij ----------
    @app.route("/admin/vrijplannen", methods=["GET", "POST"])
    @admin_vereist
    def admin_vrijplannen():
        act = request.args.get("activiteit", "")
        activiteit_id = int(act) if act.isdigit() else None
        activiteit_naam = None
        if activiteit_id is not None:
            activiteit_naam = db.naam_van_activiteit(activiteit_id)
            if activiteit_naam is None:
                abort(404)
        slots, subs = db.haal_vrijplannen(activiteit_id)

        if request.method == "POST":
            geldig = {sc["id"] for sc in subs}
            keuzes = {s["id"]: [int(x) for x in request.form.getlist(f"sub_{s['id']}")
                                if x.isdigit() and int(x) in geldig]
                      for s in slots}
            db.sla_vrijplannen_op(keuzes)
            flash("Opgeslagen.", "success")
            if activiteit_id is not None:
                return redirect(url_for("admin_vrijplannen", activiteit=activiteit_id))
            return redirect(url_for("admin_vrijplannen"))
        return render_template("vrijplannen.html", slots=slots, subs=subs,
                               activiteit_naam=activiteit_naam)

    # ---------- minimum aantal leiding per speltak per slot ----------
    @app.route("/admin/minimum", methods=["GET", "POST"])
    @admin_vereist
    def admin_minimum():
        slots, speltakken, aantallen, codes = db.haal_minimum_matrix()
        opties = rolopties()

        if request.method == "POST":
            nieuwe, fouten = [], []
            for s in slots:
                naam_slot = f"{s['dag']} {s['start']} {schoon(s['titel'])}"
                rij = []
                for sp in speltakken:
                    tekst = request.form.get(f"min_{s['id']}_{sp['id']}", "").strip()
                    if tekst == "":
                        continue
                    if not tekst.isdigit() or int(tekst) > 20:
                        fouten.append(f"{naam_slot}, {sp['naam']}: vul een getal van 0 tot 20 in.")
                        continue
                    if int(tekst) > 0:
                        rij.append((sp["id"], int(tekst)))
                if not rij:
                    continue
                code = request.form.get(f"code_{s['id']}", "")
                if code not in opties:
                    fouten.append(f"{naam_slot}: kies een rolcode voor de ingedeelde leiding.")
                    continue
                for speltak_id, aantal in rij:
                    nieuwe.append((s["id"], speltak_id, code, aantal))
            if fouten:
                for f in fouten:
                    flash(f, "danger")
                flash("Er is niets opgeslagen. Verbeter de regels hierboven en probeer opnieuw.", "warning")
                return redirect(url_for("admin_minimum"))
            db.sla_minimum_op(nieuwe)
            flash(f"Opgeslagen: {len(nieuwe)} regels.", "success")
            return redirect(url_for("admin_minimum"))

        return render_template("minimum.html", slots=slots, speltakken=speltakken,
                               aantallen=aantallen, codes=codes, opties=opties)