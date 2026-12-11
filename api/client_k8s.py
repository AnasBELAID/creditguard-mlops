"""Interroge le Service Kubernetes pendant N secondes et resume les reponses (TP8).
Usage dans le cluster : python api/client_k8s.py DUREE   (API_KEY dans l'environnement)"""
import collections
import json
import os
import sys
import time
import urllib.request

URL = os.getenv("URL_API", "http://creditguard-api")      # le nom du Service suffit dans le cluster
DUREE = int(sys.argv[1]) if len(sys.argv) > 1 else 10
ENTETES = {"Content-Type": "application/json", "X-API-Key": os.environ["API_KEY"]}
CORPS = json.dumps(json.load(open("configs/client_reference.json"))["valeurs"]).encode()


def appeler(chemin, corps=None):
    req = urllib.request.Request(URL + chemin, corps, ENTETES)
    return json.load(urllib.request.urlopen(req, timeout=2))


par_pod, probas, fin = collections.Counter(), set(), time.time() + DUREE
while time.time() < fin:
    versions, pods, erreurs, t0 = collections.Counter(), set(), 0, time.time()
    while time.time() - t0 < 2:                           # un bilan toutes les 2 secondes
        try:
            sante = appeler("/health")                    # quel pod, quelle version ?
            probas.add(appeler("/v1/predict", CORPS)["probabilite"])
            versions["v" + sante["version_service"]] += 1
            pods.add(sante["hote"])
            par_pod[sante["hote"]] += 1
        except Exception:
            erreurs += 1
        time.sleep(0.05)
    print(time.strftime("%H:%M:%S"), dict(versions), "pods:", len(pods), "erreurs:", erreurs, flush=True)
print("reponses par pod :", dict(par_pod))
print("probabilites du client de reference :", sorted(probas))
