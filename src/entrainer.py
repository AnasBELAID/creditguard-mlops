"""Etape 2 du pipeline : entrainement sur data/processed/train.csv uniquement."""
from pathlib import Path

import joblib
import pandas as pd

from creditguard.config import charger_config, charger_params
from creditguard.data import separer
from creditguard.modele import construire_modele

C, P = charger_config(), charger_params()["entrainement"]
X, y = separer(pd.read_csv(C["donnees"]["train"]))      # entree : sortie de l'etape 1
modele = construire_modele(P).fit(X, y)
sortie = Path(C["modele"]["chemin"])
sortie.parent.mkdir(parents=True, exist_ok=True)
joblib.dump(modele, sortie)                              # sortie : l'artefact modele
print(f"entrainement : modele ecrit dans {sortie}")
