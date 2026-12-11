"""Choisit le client de reference (fil rouge) dans le jeu de test : un vrai defaut dont la
probabilite donnee par creditguard-model@production est la plus proche de 0.65 (cas ni
evident ni impossible). Ecrit configs/client_reference.json avec ses 23 valeurs."""
import json

import mlflow
import mlflow.sklearn
import pandas as pd

from creditguard.config import charger_config
from creditguard.data import CIBLE, FEATURES

C = charger_config()
mlflow.set_tracking_uri(C["mlflow"]["tracking_uri"])
m = mlflow.sklearn.load_model(f"models:/{C['mlflow']['modele_registre']}@production")

test = pd.read_csv(C["donnees"]["test"])
proba = m.predict_proba(test[FEATURES])[:, 1]
candidats = test[test[CIBLE] == 1].assign(proba=proba[test[CIBLE] == 1])
ligne = (candidats["proba"] - 0.65).abs().idxmin()          # position dans test.csv
client = {c: int(test.loc[ligne, c]) for c in FEATURES}

ref = {"ligne_test_csv": int(ligne), "defaut_reel": int(test.loc[ligne, CIBLE]), "valeurs": client}
with open("configs/client_reference.json", "w", encoding="utf-8") as f:
    json.dump(ref, f, indent=2)
print("client de reference : ligne", ligne, "de data/processed/test.csv, defaut reel = 1")
print(json.dumps(client))
print("P(defaut) avec creditguard-model@production :", round(float(proba[ligne]), 4))
