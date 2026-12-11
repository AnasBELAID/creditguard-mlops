"""Recree models/model_production.pkl (creditguard-model v6) sans MLflow ni recherche FLAML.
Utile apres un clone : le .pkl n'est pas dans Git. Les reglages trouves par FLAML sont dans
configs/reglages_production.json ; memes donnees + memes reglages = memes probabilites.
A lancer apres "dvc repro". Ne remplace jamais un fichier existant."""
import json
import sys
from pathlib import Path

import joblib
import pandas as pd
from lightgbm import LGBMClassifier

from creditguard.config import charger_config
from creditguard.data import separer

SORTIE = Path("models/model_production.pkl")
REFERENCE, ATTENDU = Path("configs/client_reference.json"), 0.6502

if SORTIE.exists():
    sys.exit(f"{SORTIE} existe deja : rien a faire")
reglages = json.loads(Path("configs/reglages_production.json").read_text(encoding="ascii"))
X, y = separer(pd.read_csv(charger_config()["donnees"]["train"]))
modele = LGBMClassifier(**reglages).fit(X, y)
client = pd.DataFrame([json.loads(REFERENCE.read_text())["valeurs"]])[list(X.columns)]
proba = round(float(modele.predict_proba(client)[0, 1]), 4)
if proba != ATTENDU:
    sys.exit(f"client de reference : {proba} au lieu de {ATTENDU}, modele non ecrit")
SORTIE.parent.mkdir(exist_ok=True)
joblib.dump(modele, SORTIE)
print(f"{SORTIE} recree, client de reference : {proba}")
