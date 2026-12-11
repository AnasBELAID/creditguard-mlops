"""Envoie N requetes avec C clients simultanes et affiche la latence.
Usage : python tests/charge.py URL N C [CLE]"""
import concurrent.futures as cf
import json
import statistics
import sys
import time
from pathlib import Path

import requests

URL = sys.argv[1]
N, C = int(sys.argv[2]), int(sys.argv[3])
H = {"X-API-Key": sys.argv[4]} if len(sys.argv) > 4 else {}
CORPS = json.loads(Path("configs/client_reference.json").read_text())["valeurs"]


def une():
    t = time.perf_counter()
    requests.post(URL, json=CORPS, headers=H, timeout=60).raise_for_status()
    return (time.perf_counter() - t) * 1000


debut = time.perf_counter()
with cf.ThreadPoolExecutor(C) as ex:
    lat = sorted(ex.map(lambda _: une(), range(N)))
total = time.perf_counter() - debut
print(f"{N} requetes, {C} clients : {N / total:.0f} req/s, "
      f"mediane {statistics.median(lat):.1f} ms, p95 {lat[int(0.95 * N)]:.1f} ms")
