"""Etape 3 du pipeline : metriques (AUC, F1, recall...) et graphiques sur le jeu de test."""
import json
from pathlib import Path

import joblib
import matplotlib
import pandas as pd

matplotlib.use("Agg")                                    # pas de fenetre graphique
import matplotlib.pyplot as plt
from sklearn.metrics import ConfusionMatrixDisplay, RocCurveDisplay

from creditguard.config import charger_config, charger_params
from creditguard.data import separer
from creditguard.modele import calculer_metriques, predire_classe

C, P = charger_config(), charger_params()
X, y = separer(pd.read_csv(C["donnees"]["test"]))
modele = joblib.load(C["modele"]["chemin"])
proba = modele.predict_proba(X)[:, 1]
seuil = P["decision"]["seuil"]
mets = calculer_metriques(y, proba, seuil)

Path("reports").mkdir(exist_ok=True)
with open(C["modele"]["rapport_metriques"], "w", encoding="utf-8") as f:
    json.dump(mets, f, indent=2)
ConfusionMatrixDisplay.from_predictions(y, predire_classe(proba, seuil))
plt.title(f"Matrice de confusion (seuil {seuil})")
plt.savefig("reports/confusion.png", dpi=110, bbox_inches="tight")
plt.close("all")
RocCurveDisplay.from_predictions(y, proba)
plt.plot([0, 1], [0, 1], "--", color="gray")
plt.savefig("reports/roc.png", dpi=110, bbox_inches="tight")
print("evaluation :", mets)
