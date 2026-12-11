"""Enregistre les 3 meilleurs runs (AUC) de l'experience registre dans creditguard-model.
A lancer une seule fois : chaque lancement cree de nouvelles versions."""
import mlflow

from creditguard.config import charger_config

M = charger_config()["mlflow"]
mlflow.set_tracking_uri(M["tracking_uri"])
exp = mlflow.get_experiment_by_name(M["experience_registre"])
runs = mlflow.search_runs([exp.experiment_id], order_by=["metrics.auc DESC"])

for _, r in runs.head(3).iterrows():
    mv = mlflow.register_model(f"runs:/{r['run_id']}/model", M["modele_registre"])
    print("version", mv.version, "-", r["tags.mlflow.runName"], "- AUC", round(r["metrics.auc"], 4))
