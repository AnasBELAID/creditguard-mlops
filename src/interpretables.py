"""TP7 activite 5 : compromis performance / lisibilite sur le meme jeu de test.
Regression logistique (montants bruts puis log) et arbres courts, compares au LightGBM."""
import json

import numpy as np
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import f1_score, roc_auc_score
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.tree import DecisionTreeClassifier, export_text

from xai_commun import CAS, SEUIL, SORTIE, X, Xte, Xtr, m, yte, ytr

res = {}
MONTANTS = ["LIMIT_BAL"] + [f"PAY_AMT{i}" for i in range(1, 7)]    # toujours >= 0


def note(nom, modele, Xt):
    p = modele.predict_proba(Xt)[:, 1]
    pred = (p >= SEUIL).astype(int)
    res[nom] = {"auc": round(roc_auc_score(yte, p), 4), "f1": round(f1_score(yte, pred), 4),
                "defauts_detectes": int(((pred == 1) & (yte == 1)).sum())}
    print(f"{nom:32s} AUC = {res[nom]['auc']:.4f} | F1 = {res[nom]['f1']:.4f} | "
          f"defauts detectes : {res[nom]['defauts_detectes']} / {int(yte.sum())}")


def logm(d):                                       # les montants agissent par ordre de grandeur
    d = d.copy()
    d[MONTANTS] = np.log1p(d[MONTANTS])
    return d


note("lightgbm creditguard@production", m, Xte)
lr_brut = make_pipeline(StandardScaler(), LogisticRegression(max_iter=2000)).fit(Xtr, ytr)
note("logistique, montants bruts", lr_brut, Xte)
lr = make_pipeline(StandardScaler(), LogisticRegression(max_iter=2000)).fit(logm(Xtr), ytr)
note("logistique, log1p(montants)", lr, logm(Xte))
coef = dict(sorted({c: round(float(v), 2) for c, v in zip(X.columns, lr[-1].coef_[0])}.items(),
                   key=lambda t: -abs(t[1]))[:6])
print("6 plus gros coefficients standardises :", coef)
cote = np.exp(lr[-1].coef_[0] / lr[0].scale_)       # effet d'une unite, multiplicateur de cote
print("cote x", round(cote[list(X.columns).index("PAY_0")], 2), "par mois de retard (PAY_0)")
for p in [2, 3, 6, None]:
    t = DecisionTreeClassifier(max_depth=p, min_samples_leaf=50, random_state=0).fit(Xtr, ytr)
    note(f"arbre profondeur {p} ({t.get_n_leaves()} feuilles)", t, Xte)
t3 = DecisionTreeClassifier(max_depth=3, min_samples_leaf=50, random_state=0).fit(Xtr, ytr)
regles = export_text(t3, feature_names=list(X.columns), decimals=1)
print(regles)
print("client de reference : feuille", t3.apply(CAS)[0], "| P =", round(t3.predict_proba(CAS)[0, 1], 3),
      "| LightGBM :", round(float(m.predict_proba(CAS)[0, 1]), 4))
open(f"{SORTIE}/arbre_profondeur3.txt", "w", encoding="ascii").write(regles)
json.dump(res, open(f"{SORTIE}/interpretables.json", "w", encoding="utf-8"), indent=2)
