"""Provoque une erreur et resume ce que la reponse revele a un attaquant."""
import re
import sys

import requests
from commun import CLIENT, verif

URL, CLE = sys.argv[1], sys.argv[2]
r = requests.post(URL, json=dict(CLIENT, LIMIT_BAL="abc"), headers={"X-API-Key": CLE},
                  timeout=5, verify=verif(URL))
lignes = r.text.splitlines()
print(f"HTTP {r.status_code} - {len(r.text)} caracteres de reponse")
fichiers = [ligne for ligne in lignes if ligne.strip().startswith('File "') and "site-packages" not in ligne]
for ligne in fichiers:
    if "api" in ligne:
        i = lignes.index(ligne)
        print("chemin et ligne du code :", ligne.strip())
        print("instruction fautive     :", lignes[i + 1].strip())
libs = sorted(set(re.findall(r"site-packages[/\\](\w+)", r.text)))
if libs:
    print("bibliotheques visibles  :", ", ".join(libs))
    print("derniere ligne          :", lignes[-1])
else:
    print("reponse                 :", r.text[:150])
