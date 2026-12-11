"""TP4 bloc A : deux references avant l'AutoML (logistique et meilleur reglage manuel du TP2)."""
import time

import mlflow
import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

from creditguard.config import charger_config, charger_params
from creditguard.data import separer
from creditguard.modele import calculer_metriques
from creditguard.suivi import connecter

C, P = charger_config(), charger_params()
Xtr, ytr = separer(pd.read_csv(C["donnees"]["train"]))
Xte, yte = separer(pd.read_csv(C["donnees"]["test"]))
seuil = P["decision"]["seuil"]

modeles = {
    "reference-logistique": make_pipeline(StandardScaler(), LogisticRegression(max_iter=2000)),
    "manuel-rf-500-12-10": RandomForestClassifier(n_estimators=500, max_depth=12,   # meilleur TP2
                                                  min_samples_leaf=10, random_state=42, n_jobs=-1),
}
connecter("creditguard-automl")
for nom, m in modeles.items():
    t0 = time.time()
    m.fit(Xtr, ytr)
    duree = round(time.time() - t0, 2)
    mets = calculer_metriques(yte, m.predict_proba(Xte)[:, 1], seuil)
    with mlflow.start_run(run_name=nom):
        mlflow.log_params({"outil": "scikit-learn", "approche": nom})
        mlflow.log_metrics(mets | {"duree_s": duree})
    print(f"{nom:22s} AUC = {mets['auc']}  F1 = {mets['f1']}  (entrainement : {duree} s)")
