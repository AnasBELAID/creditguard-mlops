# TP09 - Bilan (API CreditGuard)

Modele servi : creditguard-model:6 (LightGBM), fichier models/model_production.pkl charge une fois.
Client de reference (ligne 1891 du test) : 0.6502 avec appel.py en HTTP (8000), en HTTPS (8443),
dans le service Flask et le service FastAPI de la partie A, et dans le test test_prediction_client_reference.

## Partie A : meme erreur client (LIMIT_BAL=abc)
- Flask : 500 INTERNAL SERVER ERROR, page HTML, rien sur le champ fautif.
- FastAPI : 422, JSON qui designe le champ (loc: body, LIMIT_BAL, int_parsing).

## Mesures (etapes 6 et 7, client sur 127.0.0.1)

| Mesure | req/s | mediane | p95 |
|---|---|---|---|
| LightGBM charge une seule fois (1 client) | 97 | 10.2 ms | 11.3 ms |
| LightGBM recharge a chaque appel (1 client) | 76 | 12.5 ms | 14.9 ms |
| Foret 44.5 Mo chargee une fois (1 client, 50 req) | 10 | 96.0 ms | 117.3 ms |
| Foret 44.5 Mo rechargee a chaque appel (1 client, 50 req) | 3 | 293.8 ms | 326.4 ms |
| 1 processus, 20 clients, 400 req | 149 | 133.1 ms | 143.5 ms |
| 2 processus, 20 clients, 400 req (8 coeurs) | 269 | 70.0 ms | 108.0 ms |

Le modele LightGBM pese 0.06 Mo : le recharger ne coute que 2.3 ms. Avec la foret du TP5 (44.5 Mo),
la meme erreur multiplie la latence par 3. Les tests passent dans les deux cas : seul un test de charge le voit.
Piege Windows : "localhost" essaie d'abord IPv6 (::1) alors qu'uvicorn ecoute sur 127.0.0.1 ;
chaque connexion perd alors environ 2 s. Toutes les mesures utilisent 127.0.0.1.

## Securite (etapes 9 a 16)

| Pratique | Attaque | Brouillon (8001, HTTP) | Version securisee (8443, HTTPS) |
|---|---|---|---|
| 1 HTTPS | espion.py | cle "admin" et les 23 valeurs du client lues en clair | octets chiffres (16 03 01 ...), reponse 0.6502 normale |
| 2 Cle d'API | deviner_cle.py | cle trouvee en 11 essais | 10 x 401 puis 429 : IP bloquee une minute apres 10 cles fausses |
| 3 Secrets | grep CLE_API, docker history | CLE_API = "admin" dans le code | os.environ["API_KEY"], cle de 43 caracteres dans .env ; image : rien dans docker history, printenv vide (Dockerfile.mauvais : cle lisible avec les deux) |
| 4 Validation | entrees_piegees.py | 4 x 200 (plafond negatif 0.6713, SEX=7 0.6502...), 2 x 500 | 6 x 422 avant le modele |
| 5 Limite de debit | inonder.py 100 req | 100 x 200 en 0.9 s | 52 x 200 puis 48 x 429 (60 par minute, 8 deja utilisees) |
| 6 Erreurs discretes | provoquer_erreur.py | 500, 6 610 caracteres : chemin, ligne, instruction, bibliotheques | 422, 154 caracteres ; brouillon corrige (debug=False) : 21 caracteres |
| 7 Sans privileges | touch dans models/ | root, fichier cree dans models/ (Dockerfile.mauvais) | utilisateur app, Permission denied |
| 8 Journal | lecture des logs | cle=admin donnees={...23 valeurs...} | id, version, proba, duree ; 10 x 401, 7 x 422, 172 x 429 visibles |

Effet de bord de la protection 2 : pendant le blocage, la bonne cle venant de la meme IP recoit aussi 429.
C'est voulu (on ne teste plus aucune cle), mais derriere un proxy partage il faudrait compter par cle et par IP.
