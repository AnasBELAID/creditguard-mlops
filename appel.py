"""Appelle l'API et affiche le code HTTP puis la reponse.
Exemples (PowerShell) :
  python appel.py GET http://localhost:8000/health
  python appel.py POST http://localhost:8000/v1/predict --cle $CLE
  python appel.py POST http://localhost:8000/v1/predict LIMIT_BAL=abc --cle $CLE
  python appel.py POST https://localhost:8443/v1/predict --cle $CLE
Le corps envoye est le client de reference (configs/client_reference.json) ;
champ=valeur le modifie, champ=- le retire."""
import json
import sys
from pathlib import Path

import requests

methode, url, args = sys.argv[1].upper(), sys.argv[2], sys.argv[3:]
entetes = {}
if "--cle" in args:                                   # cle d'API dans l'en-tete X-API-Key
    i = args.index("--cle")
    entetes["X-API-Key"] = args[i + 1]
    args = args[:i] + args[i + 2:]


def valeur(texte):                                    # "1800" -> 1800, "abc" -> "abc"
    for conversion in (int, float):
        try:
            return conversion(texte)
        except ValueError:
            pass
    return texte


racine = Path(__file__).resolve().parent
corps = json.loads((racine / "configs" / "client_reference.json").read_text())["valeurs"]
for a in args:
    champ, texte = a.split("=", 1)
    if texte == "-":
        corps.pop(champ, None)
    else:
        corps[champ] = valeur(texte)

certificat = racine / "certs" / "client.pem"
r = requests.request(methode, url, headers=entetes, timeout=10,
                     verify=str(certificat) if url.startswith("https") else True,
                     json=corps if methode == "POST" else None)
print(r.status_code, r.reason)
print(r.text[:400])
