"""Site Flask VERSION 1 (TP10 etape 4) : le modele est charge DANS le site.
Seule verification : est-ce un nombre ? Lancer : flask --app web_flask/app_v1 run --port 5001"""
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
    if request.method == "POST":                          # le formulaire vient d'etre envoye
        try:
            donnees = {c: float(request.form[c]) for c, *_ in CHAMPS}
        except ValueError:                                # seule verification : est-ce un nombre ?
            erreur = "Tous les champs doivent etre des nombres."
        else:
            p = float(modele.predict_proba(pd.DataFrame([donnees]))[0, 1])
            resultat = {"defaut": p >= SEUIL, "probabilite": round(p, 4)}
    return render_template("verifier.html", champs=CHAMPS, resultat=resultat, erreur=erreur,
                           valeurs=request.form or REF, version="version 1 : sans bornes")
