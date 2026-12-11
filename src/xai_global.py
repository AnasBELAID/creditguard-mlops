"""TP7 activite 2.2 : SHAP global. TreeExplainer en sortie "probabilite" (interventionnel, fond de
100 clients d'entrainement) : les contributions s'additionnent a la probabilite de defaut."""
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
import shap  # noqa: E402

from xai_commun import SORTIE, m, Xte, Xtr  # noqa: E402


def explicateur():
    fond = Xtr.sample(100, random_state=0)                      # population de reference
    return shap.TreeExplainer(m, data=fond, model_output="probability")


if __name__ == "__main__":
    Xs = Xte.sample(400, random_state=0)                        # 400 clients du test
    sv = explicateur()(Xs)
    if sv.values.ndim == 3:                                     # certaines versions : 2 classes
        sv = sv[:, :, 1]
    print("valeur de base :", round(float(np.ravel(sv.base_values)[0]), 4))
    imp = pd.Series(np.abs(sv.values).mean(0), index=Xs.columns).sort_values(ascending=False)
    print(imp.round(4).to_string())
    imp.round(4).to_json(f"{SORTIE}/shap_importance.json")
    shap.plots.beeswarm(sv, max_display=12, show=False)
    plt.tight_layout()
    plt.savefig(f"{SORTIE}/shap_global.png", dpi=120)
    plt.close("all")
    plt.scatter(Xs["PAY_0"], sv[:, "PAY_0"].values, c=Xs["LIMIT_BAL"], cmap="coolwarm", s=12)
    plt.xlabel("PAY_0 (retard du dernier mois, en mois)")
    plt.ylabel("contribution SHAP de PAY_0")
    plt.colorbar(label="LIMIT_BAL")
    plt.tight_layout()
    plt.savefig(f"{SORTIE}/shap_pay0.png", dpi=120)
    print("graphiques ecrits")
