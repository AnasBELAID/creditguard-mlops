"""Envoie N requetes le plus vite possible et compte les codes HTTP recus."""
import collections
import sys
import time

import requests
from commun import CLIENT, verif

URL, CLE, N = sys.argv[1], sys.argv[2], int(sys.argv[3])
session = requests.Session()
codes = collections.Counter()
debut = time.perf_counter()
for _ in range(N):
    r = session.post(URL, json=CLIENT, headers={"X-API-Key": CLE}, timeout=5, verify=verif(URL))
    codes[r.status_code] += 1
print(f"{N} requetes en {time.perf_counter() - debut:.1f} s")
for code, nombre in sorted(codes.items()):
    print(f"  HTTP {code} : {nombre}")
