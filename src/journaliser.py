"""Relie un run MLflow a la version exacte des donnees (empreinte md5 lue dans le ticket DVC)."""
import json
import subprocess

import mlflow
import pandas as pd
import yaml

from creditguard.config import charger_config, charger_params
from creditguard.suivi import connecter

C, P = charger_config(), charger_params()
connecter("creditguard-dvc")

ticket = yaml.safe_load(open("data/raw/credit_default.csv.dvc", encoding="utf-8"))["outs"][0]
mets = json.load(open(C["modele"]["rapport_metriques"], encoding="utf-8"))
commit = subprocess.getoutput("git rev-parse --short HEAD")
n = len(pd.read_csv(C["donnees"]["brut"]))

with mlflow.start_run(run_name=f"donnees-{ticket['md5'][:8]}"):
    mlflow.log_params(P["entrainement"])
    mlflow.log_metrics(mets)
    mlflow.set_tags({"commit": commit,                    # quel code
                     "donnees_md5": ticket["md5"],        # quelles donnees, exactement
                     "donnees_lignes": n})
    mlflow.log_artifact("dvc.lock")                       # la photo complete du pipeline
print("run MLflow cree : donnees", ticket["md5"][:8], "-", n, "lignes | AUC", mets["auc"])
