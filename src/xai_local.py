"""TP7 activite 3 : explication locale SHAP du client de reference et du client de test le plus
risque. Verifie l'efficacite : base + somme des contributions = probabilite predite."""
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import shap  # noqa: E402

from xai_commun import CAS, SORTIE, Xte, m, yte  # noqa: E402
from xai_global import explicateur  # noqa: E402

ex = explicateur()
proba = m.predict_proba(Xte)[:, 1]
idx = Xte.index[proba.argmax()]                                   # le client de test le plus risque
for nom, x in [("reference", CAS), (f"test_{idx}", Xte.loc[[idx]])]:
    e = ex(x)[0]
    if e.values.ndim == 2:
        e = e[:, 1]
    base = float(np.ravel(e.base_values)[0])
    print(f"--- {nom} :", x.iloc[0].to_dict())
    print("valeur de base :", round(base, 4))
    for col, c in sorted(zip(x.columns, e.values), key=lambda t: -abs(t[1]))[:8]:
        print(f"  {col:10s} = {x.iloc[0][col]:>8} : {c:+.4f}")
    print("  (15 autres)       :", f"{sum(sorted(e.values, key=abs)[:15]):+.4f}")
    print("base + somme   :", round(base + float(e.values.sum()), 4),
          "| prediction :", round(float(m.predict_proba(x)[0, 1]), 4))
    if nom != "reference":
        print("defaut reel :", int(yte.loc[idx]))
    shap.plots.waterfall(e, max_display=10, show=False)
    plt.tight_layout()
    plt.savefig(f"{SORTIE}/shap_{nom.split('_')[0]}.png", dpi=120)
    plt.close("all")
