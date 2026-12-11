"""Outils communs pour MLflow : tracabilite (commit, auteur, empreinte des donnees)."""
import hashlib
import subprocess
from pathlib import Path

import mlflow

from creditguard.config import charger_config

# Types que skops doit accepter pour relire une foret (comme au TP2)
SKOPS_TYPES = ["sklearn.tree._tree.Tree"]


def connecter(experience):
    c = charger_config()["mlflow"]
    mlflow.set_tracking_uri(c["tracking_uri"])
    mlflow.set_experiment(experience)
    return c


def empreinte(chemin):
    """md5 du fichier, calcule comme DVC."""
    return hashlib.md5(Path(chemin).read_bytes()).hexdigest()


def tags_tracabilite(chemin_donnees):
    def git(*args):
        return subprocess.run(["git", *args], capture_output=True, text=True).stdout.strip()

    return {"auteur": git("config", "user.name") or "inconnu",
            "commit": git("rev-parse", "--short", "HEAD"),
            "jeu_de_donnees": "UCI 350 default of credit card clients",
            "donnees_md5": empreinte(chemin_donnees)}
