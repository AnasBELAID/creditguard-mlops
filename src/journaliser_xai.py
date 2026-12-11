"""TP7 activite 6 : archive les explications dans MLflow, reliees a la version du modele
(registre) et aux donnees (md5 du ticket DVC, tag git), puis marque la version du modele."""
import subprocess
from pathlib import Path

import mlflow
import yaml
from mlflow import MlflowClient
from sklearn.metrics import f1_score, precision_score, recall_score, roc_auc_score

from xai_commun import ALIAS, NOM, SEUIL, SORTIE, VERSION, Xte, m, yte


def git(*args):
    return subprocess.run(["git", *args], capture_output=True, text=True).stdout.strip()


ticket = yaml.safe_load(open("data/raw/credit_default.csv.dvc", encoding="utf-8"))["outs"][0]
proba = m.predict_proba(Xte)[:, 1]
pred = (proba >= SEUIL).astype(int)
mlflow.set_experiment("creditguard-explicabilite")
with mlflow.start_run(run_name=f"xai-{NOM}-v{VERSION.version}") as run:
    mlflow.set_tags({"modele": NOM, "alias": ALIAS,                        # QUEL modele
                     "modele_version": VERSION.version, "modele_run_id": VERSION.run_id,
                     "donnees": "data/raw/credit_default.csv",            # SUR quelles donnees
                     "donnees_md5": ticket["md5"], "donnees_version_dvc": git("describe", "--tags"),
                     "commit": git("rev-parse", "HEAD"), "jeu_explique": "data/processed/test.csv",
                     "methodes": "permutation ; SHAP TreeExplainer (probabilite) ; LIME ; biais"})
    mlflow.log_params({"shap_echantillon": 400, "shap_fond": 100, "lime_num_samples": 2000,
                       "lime_random_state": 0, "permutation_n_repeats": 10, "seuil_decision": SEUIL})
    mlflow.log_metrics({"auc": roc_auc_score(yte, proba), "f1": f1_score(yte, pred),
                        "precision": precision_score(yte, pred), "recall": recall_score(yte, pred)})
    for f in sorted(Path(SORTIE).glob("*.*")):                            # graphiques, LIME, JSON
        if f.suffix in (".png", ".html", ".json", ".txt"):
            mlflow.log_artifact(str(f), artifact_path="explications")
    Path(SORTIE, "run_xai.txt").write_text(run.info.run_id, encoding="ascii")
MlflowClient().set_model_version_tag(NOM, VERSION.version, "explications_run", run.info.run_id)
print("run", run.info.run_id[:8], ": explications du modele", NOM, "v" + VERSION.version, "archivees")
