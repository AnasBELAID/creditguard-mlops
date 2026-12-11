"""TP9 partie A : service minimal en Flask (aucun schema). Ne pas deployer."""
import joblib
import pandas as pd
from flask import Flask, jsonify, request

app = Flask(__name__)
modele = joblib.load("models/model_production.pkl")            # charge une seule fois
VARIABLES = list(modele.feature_names_in_)


@app.get("/health")
def health():
    return jsonify(statut="ok")


@app.post("/predict")
def predict():
    donnees = request.get_json()                                # le corps JSON de la requete
    X = pd.DataFrame([donnees])[VARIABLES].astype(float)
    p = float(modele.predict_proba(X)[0, 1])
    return jsonify(defaut=p >= 0.3, probabilite=round(p, 4))
