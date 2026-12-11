"""Orchestre les trois etapes dans MLflow (run parent + 3 runs enfants) et applique la
regle de validation : le modele n'est enregistre dans le registre que si AUC >= seuil."""
import json
import subprocess
import sys

import joblib
import mlflow
import mlflow.sklearn
import pandas as pd

from creditguard.config import charger_config, charger_params
from creditguard.data import FEATURES
from creditguard.suivi import SKOPS_TYPES, connecter, tags_tracabilite

C, P = charger_config(), charger_params()
M = connecter(C["mlflow"]["experience_pipeline"])


def lancer(etape):
    subprocess.run([sys.executable, f"src/{etape}.py"], check=True)   # le python de .venv


refuse = False
with mlflow.start_run(run_name="pipeline"):                              # run PARENT
    mlflow.set_tags(tags_tracabilite(C["donnees"]["brut"]))
    with mlflow.start_run(run_name="preparer", nested=True):             # enfant 1
        lancer("preparer")
        mlflow.log_params(P["preparation"])
    with mlflow.start_run(run_name="entrainer", nested=True):            # enfant 2
        lancer("entrainer")
        mlflow.log_params(P["entrainement"])
    with mlflow.start_run(run_name="evaluer", nested=True):              # enfant 3
        lancer("evaluer")
        mets = json.load(open(C["modele"]["rapport_metriques"], encoding="utf-8"))
        mlflow.log_metrics(mets)
        mlflow.log_param("seuil_decision", P["decision"]["seuil"])
        mlflow.log_artifact("reports/confusion.png")
        mlflow.log_artifact("reports/roc.png")

    seuil = P["validation"]["seuil_auc"]
    mlflow.log_param("seuil_auc", seuil)
    mlflow.log_metrics(mets)                                             # visible au niveau parent
    if mets["auc"] >= seuil:                                            # REGLE DE VALIDATION
        exemple = pd.read_csv(C["donnees"]["test"])[FEATURES].head(3)
        mlflow.sklearn.log_model(joblib.load(C["modele"]["chemin"]), name="model",
                                 input_example=exemple,
                                 registered_model_name=M["modele_registre"],
                                 skops_trusted_types=SKOPS_TYPES)
        mlflow.set_tag("statut", "accepte")
        print(f"modele accepte (AUC {mets['auc']} >= {seuil}) et enregistre")
    else:
        mlflow.set_tag("statut", "refuse")
        refuse = True

if refuse:
    raise SystemExit(f"modele refuse : AUC {mets['auc']} < seuil {seuil}")
