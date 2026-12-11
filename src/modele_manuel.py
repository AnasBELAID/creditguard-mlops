"""TP5 bloc B : le meilleur reglage manuel (foret 500/12/10) suit le meme chemin."""
import time
from pathlib import Path

import joblib
import mlflow
import mlflow.sklearn
import pandas as pd
from mlflow.models import infer_signature

from creditguard.config import charger_config, charger_params
from creditguard.data import separer
from creditguard.modele import calculer_metriques, construire_modele
from creditguard.suivi import SKOPS_TYPES, connecter, tags_tracabilite

C, P = charger_config(), charger_params()
Xtr, ytr = separer(pd.read_csv(C["donnees"]["train"]))
Xte, yte = separer(pd.read_csv(C["donnees"]["test"]))
reglages = {"n_estimators": 500, "max_depth": 12, "min_samples_leaf": 10, "random_state": 42}

t0 = time.time()
modele = construire_modele(reglages).fit(Xtr, ytr)
duree = round(time.time() - t0, 1)
proba = modele.predict_proba(Xte)[:, 1]
mets = calculer_metriques(yte, proba, P["decision"]["seuil"])
Path("models").mkdir(exist_ok=True)
joblib.dump(modele, "models/model_manuel.pkl")
print("modele manuel :", mets, "| entrainement", duree, "s")

connecter("creditguard-automl-deploiement")
with mlflow.start_run(run_name="manuel-rf-500-12-10"):
    mlflow.log_params({"outil": "scikit-learn"} | reglages | {"seuil_decision": P["decision"]["seuil"]})
    mlflow.log_metrics(mets | {"duree_entrainement_s": duree})
    mlflow.set_tags(tags_tracabilite(C["donnees"]["brut"]))
    info = mlflow.sklearn.log_model(modele, name="model", input_example=Xte.head(3),
                                    signature=infer_signature(Xte, proba),
                                    registered_model_name="creditguard-manuel",
                                    skops_trusted_types=SKOPS_TYPES)
print("enregistre : creditguard-manuel, version", info.registered_model_version)
