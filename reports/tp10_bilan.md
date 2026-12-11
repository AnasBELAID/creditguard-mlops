# TP10 - Bilan

Parcours mobile : React Native (Expo), teste dans le navigateur (Chrome, port 8081).
Pas d'essai sur un vrai telephone.

## Contrat

Envoi : POST /v1/predict, en-tete X-API-Key, 23 entiers.

| Champ envoye | Bornes | | Champ renvoye | Type |
|---|---|---|---|---|
| LIMIT_BAL | 1 000 a 2 000 000 | | defaut | booleen |
| SEX | 1 a 2 | | probabilite | nombre (4 decimales) |
| EDUCATION | 1 a 4 | | version_modele | texte |
| MARRIAGE | 1 a 3 | | id_requete | texte (8 caracteres) |
| AGE | 18 a 100 | | | |
| PAY_0, PAY_2 a PAY_6 | -2 a 9 | | | |
| BILL_AMT1 a 6 | -1 000 000 a 5 000 000 | | | |
| PAY_AMT1 a 6 | 0 a 5 000 000 | | | |

## Flask et Django

| Test | Flask v1 | Flask v2 | Django |
|---|---|---|---|
| Client de reference | 0.6502 | 0.6502 | 0.6502 |
| LIMIT_BAL = -5 | 0.6713 (accepte a tort) | refuse | refuse |
| API arretee | sans objet | sans objet | Service de prediction indisponible |

## Plan de tests (API dans un conteneur)

| # | Test | Obtenu | OK |
|---|---|---|---|
| 1 | Mobile, client de reference | Defaut probable, 0.6502, creditguard-model:6, reference ee2a1cbe | oui |
| 2 | Mobile, LIMIT_BAL = -5 | Donnees refusees : une valeur est hors bornes ou manquante. | oui |
| 3 | Mobile, mauvaise cle | Cle de l'application refusee par le serveur. | oui |
| 4 | Conteneur arrete | Mobile : Serveur injoignable. Django : Service de prediction indisponible. | oui |
| 5 | API muette (port 8998) | Le serveur ne repond pas, au bout de 8.1 s | oui |
| 6 | Mobile web sans CORS | Serveur injoignable ; console : blocked by CORS policy ; journal : OPTIONS 400 | oui |
| 7 | Django, LIMIT_BAL = -5 | refuse, aucune ligne de plus dans le journal de l'API | oui |
| 8 | Telephone en mode avion | non fait (pas de telephone) | - |

Tests 1 a 6 joues dans Chrome sans fenetre, pilote par un script : remplissage du champ, clic sur Verifier,
lecture du message. Pour les tests 3 et 5, la cle et l'adresse ont ete changees dans la page.

## Trace

Reference mobile : ee2a1cbe. Reference Django : 8512ee07. Lignes du journal (docker logs creditguard-api) :

    2026-12-11 13:44:31,428 INFO prediction id=ee2a1cbe client=mobile version=creditguard-model:6 proba=0.6502 defaut=True duree_ms=6.8
    2026-12-11 13:44:42,503 INFO prediction id=8512ee07 client=serveur version=creditguard-model:6 proba=0.6502 defaut=True duree_ms=2.8
