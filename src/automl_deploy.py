"""TP5 bloc A : recherche FLAML (90 s), export du modele gagnant, controle, enregistrement
dans le registre sous le nom creditguard-automl."""
import time
from pathlib import Path

import joblib
import mlflow
import mlflow.sklearn
import numpy as np
import pandas as pd
from flaml import AutoML
from mlflow.models import infer_signature

from creditguard.config import charger_config, charger_params
from creditguard.data import separer
from creditguard.modele import FAMILLES_FLAML, calculer_metriques
from creditguard.suivi import connecter, tags_tracabilite

BUDGET = 90
C, P = charger_config(), charger_params()
Xtr, ytr = separer(pd.read_csv(C["donnees"]["train"]))
Xte, yte = separer(pd.read_csv(C["donnees"]["test"]))
seuil = P["decision"]["seuil"]

Path("reports").mkdir(exist_ok=True)
Path("models").mkdir(exist_ok=True)
automl = AutoML()
t0 = time.time()
automl.fit(Xtr, ytr, task="classification", metric="roc_auc", time_budget=BUDGET, seed=42, verbose=0,
           estimator_list=FAMILLES_FLAML, log_file_name="reports/flaml_tp5.log")
duree = round(time.time() - t0, 1)

modele = automl.model.estimator            # le modele sous-jacent, sans la machinerie FLAML
p_flaml = automl.predict_proba(Xte)[:, 1]
p_modele = modele.predict_proba(Xte)[:, 1]
mets = calculer_metriques(yte, p_modele, seuil)
print("famille retenue     :", automl.best_estimator, "| classe :", type(modele).__name__)
print("AUC (objet FLAML)   :", calculer_metriques(yte, p_flaml, seuil)["auc"])
print("AUC (modele exporte):", mets["auc"], " <- doit etre identique")
print("probabilites identiques :", bool(np.allclose(p_flaml, p_modele)))
joblib.dump(modele, "models/model_automl.pkl")                     # copie locale (taille)

connecter("creditguard-automl-deploiement")
with mlflow.start_run(run_name=f"automl-{BUDGET}s"):
    mlflow.log_params({"outil": "flaml", "budget_s": BUDGET, "famille": automl.best_estimator,
                       "seuil_decision": seuil})
    mlflow.log_params({f"cfg_{k}": v for k, v in automl.best_config.items()})
    mlflow.log_metrics(mets | {"duree_recherche_s": duree})
    mlflow.set_tags(tags_tracabilite(C["donnees"]["brut"]))
    mlflow.log_artifact("reports/flaml_tp5.log")
    info = mlflow.sklearn.log_model(modele, name="model", input_example=Xte.head(3),
                                    signature=infer_signature(Xte, p_modele),
                                    registered_model_name="creditguard-automl",
                                    serialization_format="cloudpickle")
print("enregistre : creditguard-automl, version", info.registered_model_version, "|", mets)
