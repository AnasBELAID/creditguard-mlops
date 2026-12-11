"""TP7 activite 2.1 : importance par permutation (baisse d'AUC sur le test) comparee a
l'importance interne de LightGBM (nombre de coupures, calculee sur l'entrainement)."""
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import pandas as pd  # noqa: E402
from sklearn.inspection import permutation_importance  # noqa: E402

from xai_commun import SORTIE, X, Xte, m, yte  # noqa: E402

r = permutation_importance(m, Xte, yte, scoring="roc_auc", n_repeats=10, random_state=0, n_jobs=-1)
interne = pd.Series(m.feature_importances_, index=X.columns)
t = pd.DataFrame({"lgbm (coupures, %)": (100 * interne / interne.sum()).round(1),
                  "permutation (perte AUC)": r.importances_mean.round(4),
                  "ecart-type": r.importances_std.round(4)}, index=X.columns)
t = t.sort_values("permutation (perte AUC)", ascending=False)
print(t.to_string())
t.to_json(f"{SORTIE}/importance.json")
t.head(12)["permutation (perte AUC)"].plot.barh(xerr=t.head(12)["ecart-type"], color="#4592EF")
plt.xlabel("perte d'AUC quand la colonne est melangee")
plt.gca().invert_yaxis()
plt.tight_layout()
plt.savefig(f"{SORTIE}/permutation.png", dpi=120)
