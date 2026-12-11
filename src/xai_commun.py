"""TP7 : module commun des scripts d'explicabilite.
Charge creditguard-model@production par son alias (comme le service de production), les jeux
train/test produits par DVC (le test est celui de l'evaluation) et le client de reference."""
import json

import mlflow
import mlflow.sklearn
import pandas as pd
from mlflow import MlflowClient

from creditguard.config import charger_config, charger_params
from creditguard.data import CIBLE, FEATURES

C, P = charger_config(), charger_params()
mlflow.set_tracking_uri(C["mlflow"]["tracking_uri"])
NOM, ALIAS = C["mlflow"]["modele_registre"], "production"
VERSION = MlflowClient().get_model_version_by_alias(NOM, ALIAS)   # numero et run d'origine
m = mlflow.sklearn.load_model(f"models:/{NOM}@{ALIAS}")           # le LGBMClassifier
SEUIL = P["decision"]["seuil"]                                      # 0.3 : choix metier

train = pd.read_csv(C["donnees"]["train"])
test = pd.read_csv(C["donnees"]["test"])
Xtr, ytr = train[FEATURES], train[CIBLE]
Xte, yte = test[FEATURES], test[CIBLE]
X = Xte

REF = json.load(open("configs/client_reference.json", encoding="utf-8"))
CAS = pd.DataFrame([REF["valeurs"]])[FEATURES]                      # client de reference
SORTIE = "reports/xai"
