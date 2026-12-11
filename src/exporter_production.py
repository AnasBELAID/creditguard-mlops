"""Exporte creditguard-model@production en fichiers locaux pour l'API (sans creer de version) :
models/model_production.pkl (le modele) et models/model_production.json (sa fiche)."""
import json
from pathlib import Path

import joblib
import mlflow
import mlflow.sklearn
from mlflow import MlflowClient

from creditguard.config import charger_config, charger_params
from creditguard.data import FEATURES

C, P = charger_config(), charger_params()
mlflow.set_tracking_uri(C["mlflow"]["tracking_uri"])
nom = C["mlflow"]["modele_registre"]
v = MlflowClient().get_model_version_by_alias(nom, "production")
modele = mlflow.sklearn.load_model(f"models:/{nom}@production")

Path("models").mkdir(exist_ok=True)
joblib.dump(modele, "models/model_production.pkl")
fiche = {"nom": nom, "version": v.version, "alias": "production", "run_id": v.run_id,
         "classe": type(modele).__name__, "seuil": P["decision"]["seuil"], "variables": FEATURES}
Path("models/model_production.json").write_text(json.dumps(fiche, indent=2), encoding="ascii")
print(f"exporte : {nom} v{v.version} ({fiche['classe']}) -> models/model_production.pkl + .json")
