"""Lecture des fichiers de configuration (configs/config.yaml et params.yaml)."""
from pathlib import Path

import yaml

RACINE = Path(__file__).resolve().parents[2]          # dossier du projet


def lire_yaml(chemin):
    with open(chemin, encoding="utf-8") as f:
        return yaml.safe_load(f)


def charger_config(chemin=None):
    return lire_yaml(chemin or RACINE / "configs" / "config.yaml")


def charger_params(chemin=None):
    return lire_yaml(chemin or RACINE / "params.yaml")
