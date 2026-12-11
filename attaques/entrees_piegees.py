"""Envoie des donnees absurdes ou malformees et affiche la reaction de l'API."""
import sys

import requests
from commun import CLIENT, verif

URL, CLE = sys.argv[1], sys.argv[2]
PIEGES = [("plafond negatif", dict(CLIENT, LIMIT_BAL=-5000)),
          ("SEX = 7", dict(CLIENT, SEX=7)),
          ("plafond gigantesque", dict(CLIENT, LIMIT_BAL=1e300)),
          ("champ en plus", dict(CLIENT, role="admin")),
          ("plafond texte", dict(CLIENT, LIMIT_BAL="abc")),
          ("champ manquant", {k: v for k, v in CLIENT.items() if k != "PAY_0"})]

for nom, corps in PIEGES:
    r = requests.post(URL, json=corps, headers={"X-API-Key": CLE}, timeout=5, verify=verif(URL))
    print(f"{nom:20} -> {r.status_code} {r.text[:60]}".replace("\n", " "))
