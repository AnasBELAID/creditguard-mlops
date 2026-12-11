"""TP4 bloc B : recherche AutoML FLAML avec un budget de temps (secondes).
Usage : python src/automl.py BUDGET"""
import sys
import time
from pathlib import Path

import mlflow
import pandas as pd
from flaml import AutoML

from creditguard.config import charger_config, charger_params
from creditguard.data import separer
from creditguard.modele import FAMILLES_FLAML, calculer_metriques
from creditguard.suivi import connecter

budget = int(sys.argv[1]) if len(sys.argv) > 1 else 60
C, P = charger_config(), charger_params()
Xtr, ytr = separer(pd.read_csv(C["donnees"]["train"]))
Xte, yte = separer(pd.read_csv(C["donnees"]["test"]))

Path("reports").mkdir(exist_ok=True)
journal = f"reports/flaml_{budget}s.log"
a = AutoML()
t0 = time.time()
a.fit(Xtr, ytr, task="classification", metric="roc_auc",        # on optimise l'AUC
      time_budget=budget, seed=42, verbose=0, estimator_list=FAMILLES_FLAML,
      log_file_name=journal, log_type="all")                      # trace de TOUS les essais
duree = round(time.time() - t0, 1)

mets = calculer_metriques(yte, a.predict_proba(Xte)[:, 1], P["decision"]["seuil"])  # test jamais vu
essayees = [k for k, v in a.best_config_per_estimator.items() if v is not None]
print(f"budget {budget} s | famille retenue : {a.best_estimator} | AUC test = {mets['auc']} | "
      f"F1 test = {mets['f1']} | {duree} s")
print("familles essayees :", essayees)
print("meilleure config :", a.best_config)

connecter("creditguard-automl")
with mlflow.start_run(run_name=f"flaml-{budget}s"):
    mlflow.log_params({"outil": "flaml", "budget_s": budget, "famille": a.best_estimator})
    mlflow.log_metrics(mets | {"auc_validation": round(1 - a.best_loss, 4), "duree_s": duree})
    mlflow.log_artifact(journal)                                  # le journal suit le run
