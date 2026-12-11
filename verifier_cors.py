"""Quelles pages web ont le droit d'appeler l'API ? (pre-verification CORS d'un navigateur)
Usage : python verifier_cors.py [URL_API]   (par defaut http://127.0.0.1:8000)"""
import sys

import requests

API = sys.argv[1] if len(sys.argv) > 1 else "http://127.0.0.1:8000"
for origine in ["http://localhost:8081", "http://localhost:8082", "http://localhost:9999"]:
    r = requests.options(f"{API}/v1/predict", timeout=5, headers={
        "Origin": origine,
        "Access-Control-Request-Method": "POST",
        "Access-Control-Request-Headers": "content-type,x-api-key"})
    autorisee = r.headers.get("access-control-allow-origin") == origine
    print(f"{origine:24} -> {r.status_code} {'autorisee' if autorisee else 'REFUSEE'}")
