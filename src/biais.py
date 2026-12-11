"""TP7 : audit de biais du modele de production sur le jeu de test, par groupe de SEX, AGE et
EDUCATION, au seuil de decision 0.3. On compare le taux reel de defaut, le taux de clients
signales, le rappel (defauts detectes) et le taux de faux positifs (bons clients signales)."""
import json

import pandas as pd
from sklearn.metrics import roc_auc_score

from xai_commun import SEUIL, SORTIE, Xte, m, yte

d = Xte.assign(y=yte.values, p=m.predict_proba(Xte)[:, 1])
d["signale"] = (d["p"] >= SEUIL).astype(int)
d["sexe"] = d["SEX"].map({1: "homme", 2: "femme"})
d["age"] = pd.cut(d["AGE"], [0, 29, 39, 49, 200], labels=["<30", "30-39", "40-49", "50+"])
d["education"] = d["EDUCATION"].map({1: "master+", 2: "universite", 3: "lycee", 4: "autre"})


def par_groupe(col):
    lignes = []
    for g, s in d.groupby(col, observed=True):
        bons, mauvais = s[s["y"] == 0], s[s["y"] == 1]
        lignes.append({"variable": col, "groupe": str(g), "n": len(s),
                       "taux_defaut_reel": round(s["y"].mean(), 3),
                       "proba_moyenne": round(s["p"].mean(), 3),
                       "taux_signale": round(s["signale"].mean(), 3),
                       "rappel": round(mauvais["signale"].mean(), 3),
                       "faux_positifs": round(bons["signale"].mean(), 3),
                       "auc": round(roc_auc_score(s["y"], s["p"]), 3)})
    return lignes


tab = pd.DataFrame([lg for col in ["sexe", "age", "education"] for lg in par_groupe(col)])
print(tab.to_string(index=False))
ecarts = {v: {k: round(float(g[k].max() - g[k].min()), 3) for k in ["rappel", "faux_positifs", "auc"]}
          for v, g in tab.groupby("variable")}
print("ecart max-min par variable :", ecarts)
json.dump({"seuil": SEUIL, "groupes": tab.to_dict(orient="records"), "ecarts": ecarts},
          open(f"{SORTIE}/biais.json", "w", encoding="utf-8"), indent=2)
