"""TP6 : le pipeline DVC devient un workflow Prefect en 4 taches observables.
Regle de qualite : AUC >= validation.seuil_auc (params.yaml), sinon le flow s'arrete."""
import json
import subprocess
import sys

import yaml
from prefect import flow, get_run_logger, task


@task(retries=2, retry_delay_seconds=10)          # 2 reessais si le pipeline echoue
def rejouer_pipeline():
    r = subprocess.run([sys.executable, "-m", "dvc", "repro"],
                       capture_output=True, text=True, encoding="utf-8", errors="replace")
    get_run_logger().info(r.stdout[-1500:])         # fin de la sortie de dvc repro
    if r.returncode != 0:
        raise RuntimeError(r.stderr[-800:])
    return "pipeline rejoue"


@task
def lire_metriques():
    with open("reports/metrics.json", encoding="utf-8") as f:
        return json.load(f)


@task                                              # aucun reessai : la regle ne change pas
def valider(mets):
    with open("params.yaml", encoding="utf-8") as f:
        seuil = yaml.safe_load(f)["validation"]["seuil_auc"]
    if mets["auc"] < seuil:                        # la regle de qualite
        raise ValueError(f"AUC {mets['auc']} < seuil {seuil} : modele refuse")
    get_run_logger().info(f"AUC {mets['auc']} >= seuil {seuil} : modele accepte")
    return True


@task
def notifier(mets):
    get_run_logger().info(f"NOTIFICATION equipe : nouveau modele valide, AUC = {mets['auc']}, "
                          f"F1 = {mets['f1']}, recall = {mets['recall']}")


@flow(name="reentrainement-creditguard", log_prints=True)
def reentrainement():
    rejouer_pipeline()
    mets = lire_metriques()
    valider(mets)                                  # leve une erreur -> notifier ne s'execute pas
    notifier(mets)


if __name__ == "__main__":
    reentrainement()
