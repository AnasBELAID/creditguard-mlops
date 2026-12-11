"""Tests de l'API (TestClient, sans serveur) : 200, 401, 422, 429 et fil rouge 0.6502."""
import json
import os
from pathlib import Path

import pytest

MODELE = Path("models/model_production.pkl")
pytestmark = pytest.mark.skipif(not MODELE.exists(), reason="modele exporte absent (CI)")

os.environ["API_KEY"] = "cle-de-test-uniquement"         # avant l'import de l'API
os.environ["LIMITE_PAR_MINUTE"] = "1000"
os.environ["CLE_APP_MOBILE"] = "cle-app-mobile-tp10"
os.environ["ORIGINES_WEB"] = "http://localhost:8081,http://localhost:8082"

if MODELE.exists():
    from fastapi.testclient import TestClient

    import api.main as api

    client = TestClient(api.app)

CLE = {"X-API-Key": "cle-de-test-uniquement"}
REF = json.loads(Path("configs/client_reference.json").read_text())["valeurs"]


@pytest.fixture(autouse=True)
def compteurs_a_zero():
    api.appels.clear()
    api.echecs.clear()


def test_health():                                       # le service repond, modele charge
    r = client.get("/health")
    assert r.status_code == 200 and r.json()["modele_charge"]


def test_prediction_client_reference():                  # fil rouge : 0.6502
    r = client.post("/v1/predict", json=REF, headers=CLE)
    assert r.status_code == 200
    corps = r.json()
    assert corps["probabilite"] == 0.6502
    assert corps["defaut"] is True
    assert corps["version_modele"] == "creditguard-model:6"
    assert set(corps) == {"defaut", "probabilite", "version_modele", "id_requete"}
    assert r.headers["X-Id-Requete"] == corps["id_requete"]


def test_model_info():
    r = client.get("/v1/model-info", headers=CLE)
    assert r.status_code == 200 and len(r.json()["variables"]) == 23


def test_sans_cle():                                     # 401
    assert client.post("/v1/predict", json=REF).status_code == 401


def test_mauvaise_cle():                                 # 401
    r = client.post("/v1/predict", json=REF, headers={"X-API-Key": "admin"})
    assert r.status_code == 401


@pytest.mark.parametrize("champ, valeur", [("LIMIT_BAL", -5), ("SEX", 3), ("AGE", 7),
                                           ("PAY_0", 12), ("LIMIT_BAL", "abc")])
def test_valeur_hors_bornes(champ, valeur):              # 422
    r = client.post("/v1/predict", json=dict(REF, **{champ: valeur}), headers=CLE)
    assert r.status_code == 422


def test_champ_manquant():                               # 422
    corps = {k: v for k, v in REF.items() if k != "AGE"}
    assert client.post("/v1/predict", json=corps, headers=CLE).status_code == 422


def test_champ_inconnu():                                # 422 (extra="forbid")
    r = client.post("/v1/predict", json=dict(REF, nom="Dupont"), headers=CLE)
    assert r.status_code == 422


def test_limite_de_debit(monkeypatch):                   # 429
    monkeypatch.setattr(api, "LIMITE", 3)
    codes = [client.post("/v1/predict", json=REF, headers=CLE).status_code for _ in range(5)]
    assert codes == [200, 200, 200, 429, 429]


def test_trop_de_cles_fausses(monkeypatch):              # 429 avant meme de tester la cle
    monkeypatch.setattr(api, "LIMITE_ECHECS", 3)
    codes = [client.post("/v1/predict", json=REF, headers={"X-API-Key": f"essai{i}"}).status_code
             for i in range(4)]
    assert codes == [401, 401, 401, 429]
    assert client.post("/v1/predict", json=REF, headers=CLE).status_code == 429


def test_cle_mobile_acceptee():                          # cle publique de l'application (TP10)
    r = client.post("/v1/predict", json=REF, headers={"X-API-Key": "cle-app-mobile-tp10"})
    assert r.status_code == 200 and r.json()["probabilite"] == 0.6502


@pytest.mark.parametrize("origine, attendu", [("http://localhost:8081", 200),
                                              ("http://localhost:8082", 200),
                                              ("http://localhost:9999", 400)])
def test_cors(origine, attendu):                         # pre-verification d'un navigateur
    r = client.options("/v1/predict", headers={"Origin": origine,
                                               "Access-Control-Request-Method": "POST",
                                               "Access-Control-Request-Headers": "content-type,x-api-key"})
    assert r.status_code == attendu
    assert (r.headers.get("access-control-allow-origin") == origine) == (attendu == 200)
