# CreditGuard MLOps

Prediction du defaut de paiement des clients de carte de credit.
Projet de fin de module "Deploiement d'IA" (EMSI, 5IASD, 2026-2027).

A partir de 23 informations sur un client (plafond, age, retards, factures, paiements), le modele donne
la probabilite qu'il ne paie pas le mois suivant. Au-dessus de 0.3, le client est signale.
Le projet va des donnees brutes jusqu'a une API sur Kubernetes, deux sites web et une application mobile.

## Donnees

UCI Machine Learning Repository, id 350, "Default of Credit Card Clients" (Taiwan, 2005) :
https://archive.ics.uci.edu/dataset/350/default+of+credit+card+clients

30 000 lignes, 23 variables, 22.1 % de defauts. Apres nettoyage : 29 965 lignes.

## Architecture

```text
 UCI 350
    |  src/telecharger.py, src/nettoyer_donnees.py
    v
 data/raw (suivi par DVC) --> dvc repro : preparer -> entrainer -> evaluer
    |                              ^                         |
    |                              | Prefect (chaque lundi)  | AUC >= 0.76 ?
    v                              | GitHub Actions (push)   v
 FLAML (AutoML) --> MLflow : suivi des essais et registre, creditguard-model v6 @production
                                   |
                                   v
                       models/model_production.pkl
                         |                      |
                         v                      v
                 API FastAPI (8000)        site Flask (5001)
                 machine, Docker ou        le modele est dans le site
                 Kubernetes (2 pods)
                   ^            ^
                   |            |
             site Django     mobile Expo
               (8080)          (8081)
```

## Client de reference

Ligne 1891 du jeu de test (`configs/client_reference.json`). Il doit donner **0.6502** partout :
script, API, conteneur, Kubernetes, Flask, Django et mobile. Une autre valeur signale une erreur.

## Tout relancer de zero (PowerShell)

Il faut Windows, Python 3.13, Git, Node.js, et pour la partie conteneurs Docker Desktop (avec WSL), kubectl et kind.
Toutes les commandes partent du dossier du projet. Utiliser `127.0.0.1` plutot que `localhost` pour les
scripts : sous Windows, `localhost` essaie d'abord IPv6 et perd environ 2 s par connexion.

### 1. Installer

```powershell
git clone https://github.com/AnasBELAID/creditguard-mlops.git
cd creditguard-mlops
py -3.13 -m venv .venv
Set-ExecutionPolicy -Scope Process -ExecutionPolicy RemoteSigned
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
pip install -e .
```

### 2. Donnees et modele

Le stockage DVC est sur le poste d'origine, donc `dvc pull` ne marche pas ailleurs.
Ces commandes refont les memes donnees et le meme modele :

```powershell
python src/telecharger.py
python src/nettoyer_donnees.py
dvc repro
python src/recreer_production.py
```

La derniere ligne doit afficher `client de reference : 0.6502`.

### 3. Fichier .env (jamais dans Git)

```powershell
$CLE = python -c "import secrets; print(secrets.token_urlsafe(32))"
$DJ  = python -c "import secrets; print(secrets.token_urlsafe(50))"
@"
API_KEY=$CLE
ORIGINES_WEB=http://localhost:8081,http://localhost:8082
CLE_APP_MOBILE=cle-app-mobile-tp10
DJANGO_SECRET_KEY=$DJ
"@ | Set-Content .env -Encoding ascii
```

### 4. Verifier

```powershell
ruff check .
pytest -q
```

Resultat attendu : `28 passed`.

### 5. API

```powershell
uvicorn api.main:app --host 127.0.0.1 --port 8000
```

Dans un autre terminal (avec .venv active) :

```powershell
$CLE = (Select-String -Path .env -Pattern '^API_KEY=(.*)$').Matches[0].Groups[1].Value
python appel.py POST http://127.0.0.1:8000/v1/predict --cle $CLE
```

Ou dans un conteneur (arreter d'abord uvicorn, meme port) :

```powershell
docker compose up -d --build
docker logs creditguard-api
docker compose down
```

### 6. Kubernetes

```powershell
docker build -t creditguard-api:1.0 .
kind create cluster --name tp-mlops
kind load docker-image creditguard-api:1.0 --name tp-mlops
$CLE = (Select-String -Path .env -Pattern '^API_KEY=(.*)$').Matches[0].Groups[1].Value
kubectl create secret generic creditguard-secret "--from-literal=API_KEY=$CLE"
kubectl apply -f k8s/
kubectl rollout status deployment/creditguard-api
kubectl apply -f k8s/exemple/client.yaml
kubectl logs -f client
```

Le client appelle l'API pendant 10 s depuis le cluster. Il doit finir par `[0.6502]`.
Pour tout supprimer : `kind delete cluster --name tp-mlops`.

### 7. Sites web

```powershell
flask --app web_flask/app run --port 5001
```

```powershell
cd web_django
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver 8080
```

Django appelle l'API : elle doit tourner sur le port 8000. L'historique est dans `/admin/`.

### 8. Mobile (Expo)

```powershell
cd mobile
npm install
npm run web
```

Test sans ecran, avec l'API sur 8000 et `python muet.py` dans un autre terminal :

```powershell
cd mobile
node essai.mjs
```

### 9. MLflow et Prefect (facultatif)

```powershell
mlflow server --host 127.0.0.1 --port 5000 --backend-store-uri sqlite:///mlflow.db --artifacts-destination ./mlartifacts
prefect server start
python flow_mlops.py
```

Une commande par terminal. Pour que le flow apparaisse dans l'interface Prefect, taper avant :
`$env:PREFECT_API_URL = "http://127.0.0.1:4200/api"`.

## Ports

| Port | Service |
|---|---|
| 5000 | MLflow |
| 4200 | Prefect |
| 8000 | API |
| 8443 | API en HTTPS |
| 5001 | Flask |
| 8080 | Django |
| 8081 | Mobile (Expo web) |
| 8090 | Kubernetes (port-forward) |
| 8998 | Serveur muet (test) |

## Dossiers

| Dossier | Contenu |
|---|---|
| `src/` | donnees, entrainement, AutoML, explications |
| `api/` | API FastAPI |
| `k8s/` | fichiers Kubernetes |
| `web_flask/`, `web_django/`, `mobile/` | les trois applications |
| `tests/`, `attaques/` | tests, mesures et essais de securite |
| `reports/` | resultats et bilans par TP |
| `docs/` | rapport, model card, liste des captures |
