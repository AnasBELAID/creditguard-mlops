"""TP7 activite 4 : explication LIME du client de reference et stabilite sur 5 graines."""
import json

import matplotlib

matplotlib.use("Agg")
import pandas as pd  # noqa: E402
from lime.lime_tabular import LimeTabularExplainer  # noqa: E402

from xai_commun import CAS, SORTIE, X, Xtr, m  # noqa: E402

SUIVIES = ["PAY_0", "PAY_2", "LIMIT_BAL", "BILL_AMT1", "PAY_4", "PAY_3"]   # top SHAP du client


def predire(a):                                     # LIME passe des tableaux NumPy
    return m.predict_proba(pd.DataFrame(a, columns=X.columns))


def expliquer(graine, n):
    ex = LimeTabularExplainer(Xtr.values, feature_names=list(X.columns),
                              class_names=["pas de defaut", "defaut"],
                              mode="classification", random_state=graine)
    return ex.explain_instance(CAS.values[0], predire, num_features=8, num_samples=n)


def poids(e):
    d = dict(e.as_list())
    return [next((v for k, v in d.items() if col in k.replace("<", " ").replace(">", " ").split()),
                 0.0) for col in SUIVIES]


e = expliquer(0, 2000)                              # explication de reference
print("regles :", [(r, round(w, 3)) for r, w in e.as_list()])
e.save_to_file(f"{SORTIE}/lime_reference.html")
fig = e.as_pyplot_figure()
fig.tight_layout()
fig.savefig(f"{SORTIE}/lime_reference.png", dpi=120)

stab = {}
for n in [500, 2000]:                               # taille du voisinage
    print(f"--- {n} voisins " + " ".join(f"{c:>10s}" for c in SUIVIES))
    lignes = []
    for graine in range(5):                         # 5 tirages : est-ce stable ?
        w = poids(expliquer(graine, n))
        lignes.append(w)
        print(f"graine {graine}      " + " ".join(f"{v:+10.3f}" for v in w))
    stab[n] = pd.DataFrame(lignes, columns=SUIVIES).round(4).to_dict(orient="list")
json.dump({"regles_graine0_2000": e.as_list(), "stabilite": stab},
          open(f"{SORTIE}/lime_stabilite.json", "w", encoding="utf-8"), indent=2)
