"""TP5 bloc E : copie le modele choisi (creditguard-automl@production) dans le registre
principal creditguard-model, lui donne l'alias production et l'exporte en fichier pour l'API.
Usage : python src/deployer_production.py [NOM_SOURCE]"""
import sys
from pathlib import Path

import joblib
import mlflow
import mlflow.sklearn
from mlflow import MlflowClient

from creditguard.config import charger_config

source = sys.argv[1] if len(sys.argv) > 1 else "creditguard-automl"
C = charger_config()
mlflow.set_tracking_uri(C["mlflow"]["tracking_uri"])
client = MlflowClient()
cible = C["mlflow"]["modele_registre"]

v = client.copy_model_version(f"models:/{source}@production", cible)
client.set_registered_model_alias(cible, "production", v.version)
client.set_model_version_tag(cible, v.version, "origine", f"{source}@production")
print(f"{cible} : version {v.version} creee depuis {source}@production, alias production")

modele = mlflow.sklearn.load_model(f"models:/{cible}@production")
Path("models").mkdir(exist_ok=True)
joblib.dump(modele, "models/model_production.pkl")
print("exporte : models/model_production.pkl (", type(modele).__name__, ")")
