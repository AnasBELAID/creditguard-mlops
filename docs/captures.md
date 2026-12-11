# Captures d'ecran a faire

Pour chaque ligne : quoi lancer ou ouvrir, puis ce qu'on doit voir sur l'image.

Avant de commencer, dans chaque terminal PowerShell :

```powershell
cd $HOME\Documents\mlops-workspace\creditguard-mlops
Set-ExecutionPolicy -Scope Process -ExecutionPolicy RemoteSigned
.\.venv\Scripts\Activate.ps1
$CLE = (Select-String -Path .env -Pattern '^API_KEY=(.*)$').Matches[0].Groups[1].Value
```

Ne jamais capturer le contenu de `.env` ni une commande ou la cle est affichee en clair.

## TP1 : donnees et EDA

| # | Faire | On doit voir |
|---|---|---|
| 1.1 | Ouvrir `notebooks/01_eda.ipynb` dans VS Code | 30 000 lignes, graphe de la cible, 22.1 % de defauts |
| 1.2 | Meme notebook, graphe PAY_0 | le taux de defaut depasse 50 % des PAY_0 = 2 |
| 1.3 | `ruff check . ; pytest -q` | All checks passed, 28 passed |

## TP2 : MLflow

Si http://127.0.0.1:5000 ne repond pas :
`mlflow server --host 127.0.0.1 --port 5000 --backend-store-uri sqlite:///mlflow.db --artifacts-destination ./mlartifacts`

| # | Faire | On doit voir |
|---|---|---|
| 2.1 | http://127.0.0.1:5000, experience `creditguard-pipeline` | le run parent et ses 3 enfants |
| 2.2 | Experience `creditguard-registre`, trier par AUC | la foret 500/12/10 en tete, AUC 0.7733 |
| 2.3 | Models, `creditguard-model` | version 6 avec l'alias production |

## TP3 : DVC

| # | Faire | On doit voir |
|---|---|---|
| 3.1 | `dvc dag` | preparer, entrainer, evaluer |
| 3.2 | `dvc metrics show` | AUC 0.7709 |
| 3.3 | `git log --oneline -- data/raw/credit_default.csv.dvc` | les versions v1 et v2 des donnees |

## TP4 et TP5 : AutoML

| # | Faire | On doit voir |
|---|---|---|
| 4.1 | Ouvrir `reports/rendement.png` | l'AUC selon le temps de recherche |
| 4.2 | Ouvrir `reports/comparatif.md` | le tableau des approches |
| 5.1 | MLflow, experience `creditguard-automl-deploiement` | le run automl-90s, AUC 0.7718 |
| 5.2 | Ouvrir `reports/tp5_comparaison.md` | LightGBM contre foret, et la decision |

## TP6 : Prefect et GitHub Actions

Terminal 1 : `prefect server start`.
Terminal 2 : `$env:PREFECT_API_URL = "http://127.0.0.1:4200/api" ; python flow_mlops.py`

| # | Faire | On doit voir |
|---|---|---|
| 6.1 | http://127.0.0.1:4200, Runs | 4 taches Completed |
| 6.2 | `python planifier.py`, puis Deployments | le deploiement hebdomadaire, lundi 6 h |
| 6.3 | GitHub, onglet Actions (apres le push) | le workflow pipeline-mlops en vert |

## TP7 : explicabilite

| # | Faire | On doit voir |
|---|---|---|
| 7.1 | Ouvrir `reports/xai/shap_global.png` | PAY_0 en premier |
| 7.2 | Ouvrir `reports/xai/shap_reference.png` | le client de reference, de 0.211 a 0.650 |
| 7.3 | Ouvrir `reports/xai/lime_reference.html` | les regles LIME du client |
| 7.4 | Ouvrir `reports/xai/biais.json` | rappel et faux positifs par sexe et age |
| 7.5 | Ouvrir `docs/model_card.md` | la fiche du modele v6 |

## TP9 : API

Terminal 1 : `uvicorn api.main:app --host 127.0.0.1 --port 8000`.
Dans le terminal 2, taper les commandes avec `$CLE` (la valeur n'apparait pas).

| # | Faire | On doit voir |
|---|---|---|
| 9.1 | http://127.0.0.1:8000/docs | les 3 routes |
| 9.2 | `python appel.py POST http://127.0.0.1:8000/v1/predict --cle $CLE` | 200, 0.6502 |
| 9.3 | `python appel.py POST http://127.0.0.1:8000/v1/predict` | 401 |
| 9.4 | `python appel.py POST http://127.0.0.1:8000/v1/predict LIMIT_BAL=-5 --cle $CLE` | 422 sur LIMIT_BAL |
| 9.5 | `python tests/charge.py http://127.0.0.1:8000/v1/predict 100 5 $CLE`, puis la commande 9.2 | 429 trop de requetes |
| 9.6 | Le terminal 1 | les lignes "prediction id=..." sans donnee du client |
| 9.7 | Ouvrir `reports/tp9_bilan.md` | le tableau des attaques |

Le test 9.5 depasse la limite de 60 requetes par minute.
Attendre une minute avant la suite, puis arreter l'API (Ctrl+C).

## TP8 : Docker et Kubernetes

| # | Faire | On doit voir |
|---|---|---|
| 8.1 | `docker images creditguard-api` | les versions de l'image |
| 8.2 | `docker compose up -d` puis la commande 9.2 | 0.6502 depuis Docker |
| 8.3 | `kubectl get deployments,services,pods` | 2 pods en 1/1 |
| 8.4 | Terminal 2 : `kubectl port-forward service/creditguard-api 8090:80`, puis la commande 9.2 sur le port 8090 | 0.6502 depuis Kubernetes |
| 8.5 | `kubectl get pods` puis `kubectl delete pod NOM` puis `kubectl get pods` | un nouveau pod apparait |
| 8.6 | Mettre "60" dans `k8s/exemple/client.yaml`, voir ci-dessous | v1.0 puis v2.0, erreurs: 0 |
| 8.7 | Version en panne, voir ci-dessous | CrashLoopBackOff, les 2 autres pods en 1/1 |

Capture 8.6 :

```powershell
kubectl delete pod client --ignore-not-found
kubectl apply -f k8s/exemple/client.yaml
kubectl wait --for=condition=Ready pod/client
kubectl set image deployment/creditguard-api api=creditguard-api:2.0
kubectl logs -f client
```

Capture 8.7, puis retour arriere :

```powershell
kubectl set image deployment/creditguard-api api=creditguard-api:2.1
kubectl rollout status deployment/creditguard-api --timeout=40s
kubectl get pods
kubectl rollout undo deployment/creditguard-api
kubectl set image deployment/creditguard-api api=creditguard-api:1.0
```

## TP10 : web et mobile

Laisser le conteneur de la capture 8.2 en marche.

| # | Faire | On doit voir |
|---|---|---|
| 10.1 | `flask --app web_flask/app_v1 run --port 5001`, http://127.0.0.1:5001, plafond -5 | 0.6713 (accepte a tort) |
| 10.2 | Arreter, `flask --app web_flask/app run --port 5001`, plafond -5 | refuse, valeur hors bornes |
| 10.3 | `cd web_django ; python manage.py runserver 8080`, http://127.0.0.1:8080, Verifier | 0.6502 et une reference |
| 10.4 | http://127.0.0.1:8080/admin/ (compte prof, mot de passe dans .env) | l'historique avec la meme reference |
| 10.5 | `cd mobile ; npm run web`, http://localhost:8081 | l'ecran de saisie |
| 10.6 | Verifier | 0.6502 et une reference |
| 10.7 | Mettre LIMIT_BAL a -5, Verifier | message "Donnees refusees" |
| 10.8 | `docker logs creditguard-api` | la meme reference qu'en 10.6 |
| 10.9 | `docker stop creditguard-api`, Verifier dans le mobile et dans Django | un message d'erreur dans les deux |
| 10.10 | `python muet.py`, mettre 8998 dans `mobile/src/config.js`, Verifier | le chargement, puis un message apres 8 s |
| 10.11 | Remettre 8000, `docker start creditguard-api` | tout remarche |

Une capture sans CORS est aussi demandee dans le TP. Arreter le conteneur, puis :

```powershell
docker stop creditguard-api
docker run -d --name sans-cors -p 8000:8000 -e API_KEY=cle-app-mobile-tp10 creditguard-api:1.0
```

Verifier dans le mobile avec la console ouverte (F12) : on doit lire "blocked by CORS policy". Pour finir :

```powershell
docker rm -f sans-cors
docker start creditguard-api
```

## GitHub

| # | Faire | On doit voir |
|---|---|---|
| 11.1 | https://github.com/AnasBELAID/creditguard-mlops | le depot public et le README |
