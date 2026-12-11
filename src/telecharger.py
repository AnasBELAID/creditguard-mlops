"""Recupere le jeu UCI 350 et l'ecrit dans data/raw (version brute, suivie par DVC)."""
from pathlib import Path

from creditguard.config import charger_config
from creditguard.data import CIBLE, telecharger

C = charger_config()
df, source = telecharger(C["donnees"]["uci_id"], C["donnees"]["url_zip"])
sortie = Path(C["donnees"]["brut"])
sortie.parent.mkdir(parents=True, exist_ok=True)
df.to_csv(sortie, index=False, lineterminator="\n")   # fins de ligne identiques partout
print(f"{sortie} ecrit ({source}) : {len(df)} lignes, {df.shape[1] - 1} variables, "
      f"{int(df[CIBLE].sum())} defauts ({df[CIBLE].mean():.1%})")
