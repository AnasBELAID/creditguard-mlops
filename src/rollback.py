"""Retour arriere par alias : le code client charge toujours @production, jamais un numero."""
import json

import mlflow
import pandas as pd
from mlflow import MlflowClient

from creditguard.config import charger_config

M = charger_config()["mlflow"]
mlflow.set_tracking_uri(M["tracking_uri"])
c, nom = MlflowClient(), M["modele_registre"]
client = json.load(open("configs/client_reference.json", encoding="utf-8"))["valeurs"]
X = pd.DataFrame([client])


def servi():
    v = c.get_model_version_by_alias(nom, "production").version
    m = mlflow.sklearn.load_model(f"models:/{nom}@production")
    print("alias production -> version", v, "| run", str(m_run(v))[:8],
          "| P(defaut) client de reference", round(float(m.predict_proba(X)[0, 1]), 4))


def m_run(version):
    return c.get_model_version(nom, version).run_id


initiale = c.get_model_version_by_alias(nom, "production").version
staging = c.get_model_version_by_alias(nom, "staging").version
print("--- etat initial")
servi()
c.set_registered_model_alias(nom, "production", staging)          # on promeut staging
print("--- apres promotion de la version", staging)
servi()
c.set_registered_model_alias(nom, "production", initiale)         # retour arriere
print("--- apres retour arriere vers la version", initiale)
servi()
