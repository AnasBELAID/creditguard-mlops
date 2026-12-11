import numpy as np

from creditguard.config import charger_config, charger_params
from creditguard.modele import calculer_metriques, construire_modele, predire_classe


def test_params_complets():
    p = charger_params()
    assert {"preparation", "entrainement", "decision", "validation"} <= set(p)
    assert 0 < p["validation"]["seuil_auc"] < 1


def test_config_nom_registre():
    assert charger_config()["mlflow"]["modele_registre"] == "creditguard-model"


def test_construire_modele():
    m = construire_modele(charger_params()["entrainement"])
    assert m.n_estimators == charger_params()["entrainement"]["n_estimators"]


def test_seuil_de_decision():
    proba = np.array([0.2, 0.5, 0.7])
    assert predire_classe(proba, 0.5).tolist() == [0, 1, 1]
    assert predire_classe(proba, 0.6).tolist() == [0, 0, 1]


def test_metriques_parfaites():
    y = np.array([0, 0, 1, 1])
    m = calculer_metriques(y, np.array([0.1, 0.2, 0.8, 0.9]))
    assert m["auc"] == 1.0 and m["f1"] == 1.0 and m["recall"] == 1.0
