"""Pose les alias : production = version de meilleure AUC, staging = la suivante."""
import mlflow
from mlflow import MlflowClient

from creditguard.config import charger_config

M = charger_config()["mlflow"]
mlflow.set_tracking_uri(M["tracking_uri"])
c, nom = MlflowClient(), M["modele_registre"]

versions = c.search_model_versions(f"name='{nom}'")
auc = {v.version: c.get_run(v.run_id).data.metrics["auc"] for v in versions}
classement = sorted(auc, key=lambda v: -auc[v])
production, staging = classement[0], classement[1]

c.set_registered_model_alias(nom, "production", production)
c.set_registered_model_alias(nom, "staging", staging)
c.update_model_version(nom, production,
                       description=f"Validee : meilleure AUC sur le jeu de test ({auc[production]:.4f})")
for a in ["staging", "production"]:
    v = c.get_model_version_by_alias(nom, a)
    print(a, "-> version", v.version, "| AUC", round(auc[v.version], 4))
