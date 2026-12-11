"""TP7 activite 7 : attache la Model Card au run des explications et a la version du modele
(description visible dans le registre + tag model_card)."""
from pathlib import Path

import mlflow
from mlflow import MlflowClient

from creditguard.config import charger_config

C = charger_config()
mlflow.set_tracking_uri(C["mlflow"]["tracking_uri"])
NOM = C["mlflow"]["modele_registre"]
c = MlflowClient()
v = c.get_model_version_by_alias(NOM, "production")
run_id = Path("reports/xai/run_xai.txt").read_text(encoding="ascii").strip()   # run de l'activite 6
with mlflow.start_run(run_id=run_id):                                          # on rouvre ce run
    mlflow.log_artifact("docs/model_card.md")
card = Path("docs/model_card.md").read_text(encoding="utf-8")
c.update_model_version(NOM, v.version, description=card)                       # visible dans le registre
c.set_model_version_tag(NOM, v.version, "model_card", "docs/model_card.md, run " + run_id[:8])
print("Model Card attachee a", NOM, "v" + v.version, "et au run", run_id[:8])
