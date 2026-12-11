"""TP4 bloc B : AUC de test en fonction du budget AutoML, avec les references en pointilles."""
import matplotlib
import mlflow

matplotlib.use("Agg")
import matplotlib.pyplot as plt

from creditguard.config import charger_config

mlflow.set_tracking_uri(charger_config()["mlflow"]["tracking_uri"])
runs = mlflow.search_runs(experiment_names=["creditguard-automl"])      # du plus recent au plus ancien

auto = runs[runs["params.outil"] == "flaml"].copy()
auto["budget"] = auto["params.budget_s"].astype(int)
auto = auto.drop_duplicates("budget").sort_values("budget")             # dernier run par budget
refs = runs[runs["params.outil"] == "scikit-learn"].drop_duplicates("tags.mlflow.runName")

plt.figure(figsize=(7, 4))
plt.plot(auto["budget"], auto["metrics.auc"], "o-", label="AutoML (FLAML)")
for b, f, fam in zip(auto["budget"], auto["metrics.auc"], auto["params.famille"]):
    print(f"flaml budget {b:4d} s -> AUC {f:.4f} ({fam})")
for _, r in refs.iterrows():
    nom, f = r["tags.mlflow.runName"], r["metrics.auc"]
    plt.axhline(f, linestyle="--", color="gray", linewidth=1)
    plt.text(auto["budget"].min(), f + 0.001, f"{nom} ({f:.4f})", fontsize=8, color="gray")
    print(f"{nom:22s} AUC {f:.4f}")
plt.xscale("log")
budgets = sorted(auto["budget"].unique())
plt.xticks(budgets, [str(b) for b in budgets])
plt.minorticks_off()
plt.xlabel("budget de calcul (secondes, echelle log)")
plt.ylabel("AUC sur le jeu de test")
plt.title("Rendement du budget de calcul")
plt.legend(loc="lower right")
plt.savefig("reports/rendement.png", dpi=120, bbox_inches="tight")
print("graphique ecrit : reports/rendement.png")
