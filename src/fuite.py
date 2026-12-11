"""TP4 bloc D : fuite de donnees. On ajoute 'nb_relances_recouvrement' : le nombre d'appels du
service de recouvrement le mois SUIVANT. Il n'existe que pour les clients deja en defaut :
au moment de la decision (avant le mois suivant), la colonne vaut toujours 0."""
import numpy as np
import pandas as pd
from flaml import AutoML

from creditguard.config import charger_config, charger_params
from creditguard.data import CIBLE
from creditguard.modele import FAMILLES_FLAML, calculer_metriques

C, P = charger_config(), charger_params()
seuil = P["decision"]["seuil"]
train, test = pd.read_csv(C["donnees"]["train"]), pd.read_csv(C["donnees"]["test"])
rng = np.random.default_rng(0)
for d in (train, test):                                    # colonne piegee
    d["nb_relances_recouvrement"] = np.where(d[CIBLE] == 1, rng.integers(1, 6, len(d)), 0)

Xtr, ytr = train.drop(columns=CIBLE), train[CIBLE]
Xte, yte = test.drop(columns=CIBLE), test[CIBLE]
a = AutoML()
a.fit(Xtr, ytr, task="classification", metric="roc_auc", time_budget=30, seed=42, verbose=0,
      estimator_list=FAMILLES_FLAML)

print("famille retenue :", a.best_estimator)
modele = a.model.estimator
if hasattr(modele, "feature_importances_"):
    imp = sorted(zip(Xtr.columns, modele.feature_importances_), key=lambda t: -t[1])[:5]
    print("5 variables les plus importantes :", [(c, round(float(v), 3)) for c, v in imp])
print("test avec la colonne piegee      :", calculer_metriques(yte, a.predict_proba(Xte)[:, 1], seuil))
Xprod = Xte.copy()
Xprod["nb_relances_recouvrement"] = 0                      # au moment de decider : aucune relance
print('"en production" (colonne a 0)    :', calculer_metriques(yte, a.predict_proba(Xprod)[:, 1], seuil))
