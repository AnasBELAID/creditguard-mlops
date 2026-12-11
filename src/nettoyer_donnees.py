"""Version 2 des donnees brutes : nettoyage documente du jeu UCI.
- suppression des lignes strictement identiques (doublons) ;
- EDUCATION 0, 5, 6 (codes absents de la documentation) -> 4 (autres) ;
- MARRIAGE 0 (code absent de la documentation) -> 3 (autres).
Le fichier data/raw/credit_default.csv est reecrit, puis suivi par DVC (dvc add)."""
import pandas as pd

from creditguard.config import charger_config
from creditguard.data import CIBLE, verifier

chemin = charger_config()["donnees"]["brut"]
df = verifier(pd.read_csv(chemin))
avant = len(df)
df = df.drop_duplicates().reset_index(drop=True)
df["EDUCATION"] = df["EDUCATION"].replace({0: 4, 5: 4, 6: 4})
df["MARRIAGE"] = df["MARRIAGE"].replace({0: 3})
df.to_csv(chemin, index=False, lineterminator="\n")
print(f"{chemin} : {avant} -> {len(df)} lignes, {int(df[CIBLE].sum())} defauts | "
      f"EDUCATION {sorted(df['EDUCATION'].unique())} | MARRIAGE {sorted(df['MARRIAGE'].unique())}")
