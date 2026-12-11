"""Donne l'alias production a la version la plus recente d'un modele du registre.
Usage : python src/promouvoir.py NOM_DU_MODELE"""
import sys

import mlflow
from mlflow import MlflowClient

from creditguard.config import charger_config

nom = sys.argv[1]
mlflow.set_tracking_uri(charger_config()["mlflow"]["tracking_uri"])
client = MlflowClient()
derniere = max(int(v.version) for v in client.search_model_versions(f"name='{nom}'"))
client.set_registered_model_alias(nom, "production", str(derniere))
print(f"{nom} : version {derniere} promue (alias production)")
