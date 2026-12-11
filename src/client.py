"""Client du service MLflow : une reponse, 10 appels d'echauffement, puis 200 appels chronometres.
Usage : python src/client.py PORT"""
import json
import statistics
import sys
import time

import requests

port = sys.argv[1] if len(sys.argv) > 1 else "8100"
URL = f"http://127.0.0.1:{port}/invocations"
client = json.load(open("configs/client_reference.json", encoding="utf-8"))["valeurs"]
CORPS = {"dataframe_records": [client]}

r = requests.post(URL, json=CORPS, timeout=10)
print("reponse :", r.status_code, r.json())
for _ in range(10):                                   # echauffement, non mesure
    requests.post(URL, json=CORPS, timeout=10)
lat = []
for _ in range(200):                                  # 200 appels mesures
    t = time.perf_counter()
    requests.post(URL, json=CORPS, timeout=10)
    lat.append((time.perf_counter() - t) * 1000)
print(f"port {port} | mediane : {statistics.median(lat):.1f} ms"
      f" | p95 : {statistics.quantiles(lat, n=20)[18]:.1f} ms")
