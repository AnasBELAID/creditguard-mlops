"""Regle de qualite pour la CI : code de sortie 1 si AUC < validation.seuil_auc."""
import json
import sys

import yaml

with open("reports/metrics.json", encoding="utf-8") as f:
    auc = json.load(f)["auc"]
with open("params.yaml", encoding="utf-8") as f:
    seuil = yaml.safe_load(f)["validation"]["seuil_auc"]

print(f"AUC = {auc} | seuil = {seuil}")
if auc < seuil:
    print("ECHEC : modele refuse")
    sys.exit(1)                                    # code 1 = etape rouge dans GitHub Actions
print("OK : modele accepte")
