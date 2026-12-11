"""Run MLflow complet : parametres, metriques, tags de tracabilite, artefacts, modele signe.
Usage : python src/train_complet.py N_ESTIMATORS MAX_DEPTH [MIN_SAMPLES_LEAF]"""
import json
import sys
from pathlib import Path

import matplotlib
import mlflow
import mlflow.sklearn
import pandas as pd

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from mlflow.models import infer_signature
from sklearn.metrics import ConfusionMatrixDisplay, RocCurveDisplay

from creditguard.config import charger_config, charger_params
from creditguard.data import separer
from creditguard.modele import calculer_metriques, construire_modele, predire_classe
from creditguard.suivi import SKOPS_TYPES, connecter, tags_tracabilite

n_estimators, max_depth = int(sys.argv[1]), int(sys.argv[2])
min_leaf = int(sys.argv[3]) if len(sys.argv) > 3 else 5
C, P = charger_config(), charger_params()
connecter(C["mlflow"]["experience_registre"])
Path("reports").mkdir(exist_ok=True)

Xtr, ytr = separer(pd.read_csv(C["donnees"]["train"]))       # meme decoupage que le pipeline
Xte, yte = separer(pd.read_csv(C["donnees"]["test"]))
reglages = {"n_estimators": n_estimators, "max_depth": max_depth, "min_samples_leaf": min_leaf,
            "random_state": 42}
seuil = P["decision"]["seuil"]

with mlflow.start_run(run_name=f"rf-{n_estimators}-{max_depth}-{min_leaf}"):
    m = construire_modele(reglages).fit(Xtr, ytr)
    proba = m.predict_proba(Xte)[:, 1]
    mets = calculer_metriques(yte, proba, seuil)

    # 1) parametres et metriques
    mlflow.log_params(reglages | {"seuil_decision": seuil, "modele": "RandomForestClassifier"})
    mlflow.log_metrics(mets)
    # 2) tags de tracabilite : qui, quel code, quelles donnees
    mlflow.set_tags(tags_tracabilite(C["donnees"]["brut"]))
    # 3) artefacts : matrice de confusion, courbe ROC, importances
    ConfusionMatrixDisplay.from_predictions(yte, predire_classe(proba, seuil))
    plt.savefig("reports/confusion.png", dpi=110, bbox_inches="tight")
    plt.close("all")
    RocCurveDisplay.from_predictions(yte, proba)
    plt.savefig("reports/roc.png", dpi=110, bbox_inches="tight")
    plt.close("all")
    imp = dict(sorted(((c, round(float(v), 4)) for c, v in zip(Xtr.columns, m.feature_importances_)),
                      key=lambda t: -t[1]))
    json.dump(imp, open("reports/importances.json", "w"), indent=2)
    for f in ["confusion.png", "roc.png", "importances.json"]:
        mlflow.log_artifact(f"reports/{f}")
    # 4) le modele, avec sa signature et son environnement
    signature = infer_signature(Xte, proba)
    mlflow.sklearn.log_model(m, name="model", input_example=Xte.head(3), signature=signature,
                             skops_trusted_types=SKOPS_TYPES)
    print(f"rf-{n_estimators}-{max_depth}-{min_leaf} :", mets)
