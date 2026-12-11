"""Etape 1 du pipeline : decoupage stratifie train / test (ne connait rien du modele)."""
from pathlib import Path

import pandas as pd
from sklearn.model_selection import train_test_split

from creditguard.config import charger_config, charger_params
from creditguard.data import CIBLE, verifier

C, P = charger_config()["donnees"], charger_params()["preparation"]
df = verifier(pd.read_csv(C["brut"]))
train, test = train_test_split(df, test_size=P["test_size"], random_state=P["random_state"],
                               stratify=df[CIBLE])
Path(C["train"]).parent.mkdir(parents=True, exist_ok=True)
train.to_csv(C["train"], index=False, lineterminator="\n")       # sortie 1
test.to_csv(C["test"], index=False, lineterminator="\n")         # sortie 2
print(f"preparation : {len(train)} lignes train / {len(test)} lignes test "
      f"(defauts : {train[CIBLE].mean():.1%} / {test[CIBLE].mean():.1%})")
