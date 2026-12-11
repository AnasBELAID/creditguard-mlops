"""Site Flask VERSION 2 (TP10 etape 5) : memes bornes que l'API, verifiees AVANT de predire.
Lancer : flask --app web_flask/app run --port 5001"""
import json
from pathlib import Path

import joblib
import pandas as pd
from flask import Flask, render_template, request

from web_flask.champs import CHAMPS

RACINE = Path(__file__).resolve().parent.parent
app = Flask(__name__)
modele = joblib.load(RACINE / "models" / "model_production.pkl")     # le modele vit DANS le site
SEUIL = json.loads((RACINE / "models" / "model_production.json").read_text())["seuil"]
REF = json.loads((RACINE / "configs" / "client_reference.json").read_text())["valeurs"]


@app.route("/", methods=["GET", "POST"])
def verifier():
    resultat = erreur = None
    if request.method == "POST":
        try:
            donnees = {c: float(request.form[c]) for c, *_ in CHAMPS}
        except ValueError:                                # est-ce un nombre ?
            erreur = "Tous les champs doivent etre des nombres."
        else:
            hors = [c for c, _, mini, maxi in CHAMPS if not mini <= donnees[c] <= maxi]
            if hors:                                      # valeur absurde : on ne predit pas
                erreur = "Valeur hors bornes : " + ", ".join(hors)
            else:
                p = float(modele.predict_proba(pd.DataFrame([donnees]))[0, 1])
                resultat = {"defaut": p >= SEUIL, "probabilite": round(p, 4)}
    return render_template("verifier.html", champs=CHAMPS, resultat=resultat, erreur=erreur,
                           valeurs=request.form or REF, version="version 2 : bornes verifiees")
