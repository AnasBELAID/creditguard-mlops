"""Outils communs aux attaques : client de reference et certificat local."""
import json
from pathlib import Path

RACINE = Path(__file__).resolve().parent.parent
CLIENT = json.loads((RACINE / "configs" / "client_reference.json").read_text())["valeurs"]
CERT = str(RACINE / "certs" / "client.pem")


def verif(url):
    return CERT if url.startswith("https") else True
