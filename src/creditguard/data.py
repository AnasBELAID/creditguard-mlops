"""Telechargement, renommage et controle du jeu UCI 350 (Default of Credit Card Clients)."""
import io
import zipfile

import pandas as pd

CIBLE = "defaut"

# Les 23 variables explicatives, dans l'ordre du fichier d'origine (X1 a X23).
FEATURES = [
    "LIMIT_BAL", "SEX", "EDUCATION", "MARRIAGE", "AGE",
    "PAY_0", "PAY_2", "PAY_3", "PAY_4", "PAY_5", "PAY_6",
    "BILL_AMT1", "BILL_AMT2", "BILL_AMT3", "BILL_AMT4", "BILL_AMT5", "BILL_AMT6",
    "PAY_AMT1", "PAY_AMT2", "PAY_AMT3", "PAY_AMT4", "PAY_AMT5", "PAY_AMT6",
]
RENOMMAGE_UCI = {f"X{i}": nom for i, nom in enumerate(FEATURES, start=1)}


def depuis_ucimlrepo(uci_id=350):
    """Recupere le jeu avec ucimlrepo : colonnes X1..X23 et Y."""
    from ucimlrepo import fetch_ucirepo

    jeu = fetch_ucirepo(id=uci_id)
    X = jeu.data.features.rename(columns=RENOMMAGE_UCI)
    y = jeu.data.targets.iloc[:, 0].rename(CIBLE)
    return pd.concat([X, y], axis=1)


def depuis_xls(octets_xls):
    """Lit le fichier .xls d'origine : la 1re ligne (X1, X2...) est un sur-titre,
    les vrais noms sont sur la 2e ligne -> header=1."""
    df = pd.read_excel(io.BytesIO(octets_xls), header=1)
    df = df.drop(columns=["ID"]).rename(columns={"default payment next month": CIBLE})
    return df


def depuis_zip_uci(url):
    import requests

    r = requests.get(url, timeout=60)
    r.raise_for_status()
    with zipfile.ZipFile(io.BytesIO(r.content)) as z:
        nom = next(n for n in z.namelist() if n.endswith(".xls"))
        return depuis_xls(z.read(nom))


def telecharger(uci_id=350, url_zip=None):
    """ucimlrepo d'abord ; en cas d'echec, le .xls depuis le site de l'UCI."""
    try:
        df = depuis_ucimlrepo(uci_id)
        source = "ucimlrepo"
    except Exception as err:                          # site indisponible, paquet absent...
        print("ucimlrepo indisponible (", type(err).__name__, ") : lecture du .xls")
        df = depuis_zip_uci(url_zip)
        source = "xls"
    return verifier(df), source


def verifier(df):
    """Controles simples : colonnes attendues, aucune valeur manquante, cible binaire."""
    attendues = FEATURES + [CIBLE]
    manquantes = set(attendues) - set(df.columns)
    if manquantes:
        raise ValueError(f"colonnes manquantes : {sorted(manquantes)}")
    df = df[attendues].astype("int64")
    if df.isna().any().any():
        raise ValueError("valeurs manquantes dans le jeu")
    if set(df[CIBLE].unique()) != {0, 1}:
        raise ValueError("la cible doit valoir 0 ou 1")
    return df


def separer(df):
    """Separe les variables explicatives et la cible."""
    return df[FEATURES], df[CIBLE]
