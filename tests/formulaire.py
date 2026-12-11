"""Envoie le formulaire d'un site (Flask ou Django) et affiche le verdict.
Usage : python tests/formulaire.py URL [champ=valeur ...]"""
import json
import re
import sys
from pathlib import Path

import requests

url, args = sys.argv[1], sys.argv[2:]
corps = json.loads(Path("configs/client_reference.json").read_text())["valeurs"]
for a in args:
    champ, valeur = a.split("=", 1)
    corps[champ] = valeur
s = requests.Session()
page = s.get(url, timeout=10).text
jeton = re.search(r'name="csrfmiddlewaretoken" value="([^"]+)"', page)
if jeton:                                               # Django : jeton CSRF obligatoire
    corps["csrfmiddlewaretoken"] = jeton.group(1)
r = s.post(url, data=corps, timeout=15, headers={"Referer": url})
blocs = re.findall(r'<(?:div|ul) class="(?:ok|alerte|errorlist)[^"]*"[^>]*>(.*?)</(?:div|ul)>', r.text, re.S)
print(r.status_code, " | ".join(re.sub(r"<[^>]+>|\s+", " ", b).strip() for b in blocs) or "(aucun message)")
