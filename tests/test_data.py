import pandas as pd
import pytest

from creditguard.data import CIBLE, FEATURES, RENOMMAGE_UCI, separer, verifier


def jeu_minimal(n=4):
    lignes = [{c: 1 for c in FEATURES} | {CIBLE: i % 2} for i in range(n)]
    return pd.DataFrame(lignes)


def test_23_variables():
    assert len(FEATURES) == 23
    assert RENOMMAGE_UCI["X1"] == "LIMIT_BAL" and RENOMMAGE_UCI["X23"] == "PAY_AMT6"


def test_verifier_ok():
    df = verifier(jeu_minimal())
    assert list(df.columns) == FEATURES + [CIBLE]


def test_verifier_colonne_manquante():
    with pytest.raises(ValueError, match="colonnes manquantes"):
        verifier(jeu_minimal().drop(columns="AGE"))


def test_verifier_cible_non_binaire():
    df = jeu_minimal()
    df.loc[0, CIBLE] = 2
    with pytest.raises(ValueError, match="0 ou 1"):
        verifier(df)


def test_separer():
    X, y = separer(jeu_minimal())
    assert X.shape == (4, 23) and y.name == CIBLE
