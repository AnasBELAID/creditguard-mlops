"""API CreditGuard securisee (TP9) : prediction du defaut de paiement d'un client de carte.
Les 8 pratiques : HTTPS (au lancement), cle d'API, secret hors du code, validation, limite de
debit, erreurs discretes, conteneur sans privileges (Dockerfile), journal sans donnee personnelle."""
import json
import logging
import os
import secrets
import socket
import time
import uuid
from collections import defaultdict, deque
from pathlib import Path

import joblib
import pandas as pd
from dotenv import load_dotenv
from fastapi import Depends, FastAPI, HTTPException, Request, Security
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from fastapi.security import APIKeyHeader
from pydantic import BaseModel, ConfigDict, Field

load_dotenv()                                        # lit .env s'il existe (jamais dans l'image)
CLE_API = os.environ["API_KEY"]                      # PRATIQUE 3 : secret lu dans l'environnement
CLES = {"serveur": CLE_API}                          # cle secrete (Django, scripts)
if os.getenv("CLE_APP_MOBILE"):                      # cle publique de l'application mobile (TP10) :
    CLES["mobile"] = os.environ["CLE_APP_MOBILE"]    # lisible dans l'app, elle identifie sans proteger
LIMITE = int(os.getenv("LIMITE_PAR_MINUTE", "60"))   # PRATIQUE 5 : requetes par minute et par cle
LIMITE_ECHECS = int(os.getenv("LIMITE_ECHECS_PAR_MINUTE", "10"))   # cles fausses par minute et par IP
CHEMIN = Path(os.getenv("MODELE_CHEMIN", "models/model_production.pkl"))
VERSION_SERVICE = os.getenv("VERSION_SERVICE", "1.0")     # version du code (mises a jour k8s)
HOTE = socket.gethostname()                          # nom du conteneur ou du pod qui repond

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
journal = logging.getLogger("creditguard-api")
modele = joblib.load(CHEMIN)                         # charge une seule fois, au demarrage
FICHE = json.loads(CHEMIN.with_suffix(".json").read_text(encoding="ascii"))
VERSION_MODELE = f"{FICHE['nom']}:{FICHE['version']}"
SEUIL = float(FICHE["seuil"])
VARIABLES = list(modele.feature_names_in_)
app = FastAPI(title="API CreditGuard - defaut de paiement", version="1.0.0", debug=False)

# CORS : une page web (Expo 8081, autre page 8082) n'a le droit d'appeler l'API que si son adresse
# figure dans ORIGINES_WEB (.env), separees par des virgules. Jamais "*".
ORIGINES = [o.strip() for o in os.getenv("ORIGINES_WEB", "").split(",") if o.strip()]
app.add_middleware(CORSMiddleware, allow_origins=ORIGINES, allow_methods=["GET", "POST"],
                   allow_headers=["Content-Type", "X-API-Key"], expose_headers=["X-Id-Requete"])
journal.info("origines web autorisees (CORS) : %s", ORIGINES or "AUCUNE")

PAY = {"ge": -2, "le": 9, "description": "retard de paiement en mois (-2 = rien a payer, -1 = paye)"}
BILL = {"ge": -1_000_000, "le": 5_000_000, "description": "montant du releve (NT$), negatif = avoir"}
PAYAMT = {"ge": 0, "le": 5_000_000, "description": "montant paye (NT$)"}


class Client(BaseModel):                             # PRATIQUE 4 : ce que l'API accepte
    model_config = ConfigDict(extra="forbid")        # champ inconnu = requete refusee
    LIMIT_BAL: int = Field(ge=1_000, le=2_000_000, description="plafond de credit (NT$)")
    SEX: int = Field(ge=1, le=2, description="1 = homme, 2 = femme")
    EDUCATION: int = Field(ge=1, le=4, description="1 master+, 2 universite, 3 lycee, 4 autre")
    MARRIAGE: int = Field(ge=1, le=3, description="1 marie, 2 celibataire, 3 autre")
    AGE: int = Field(ge=18, le=100, description="age en annees")
    PAY_0: int = Field(**PAY)
    PAY_2: int = Field(**PAY)
    PAY_3: int = Field(**PAY)
    PAY_4: int = Field(**PAY)
    PAY_5: int = Field(**PAY)
    PAY_6: int = Field(**PAY)
    BILL_AMT1: int = Field(**BILL)
    BILL_AMT2: int = Field(**BILL)
    BILL_AMT3: int = Field(**BILL)
    BILL_AMT4: int = Field(**BILL)
    BILL_AMT5: int = Field(**BILL)
    BILL_AMT6: int = Field(**BILL)
    PAY_AMT1: int = Field(**PAYAMT)
    PAY_AMT2: int = Field(**PAYAMT)
    PAY_AMT3: int = Field(**PAYAMT)
    PAY_AMT4: int = Field(**PAYAMT)
    PAY_AMT5: int = Field(**PAYAMT)
    PAY_AMT6: int = Field(**PAYAMT)


class Prediction(BaseModel):                         # ce que l'API renvoie (contrat fixe)
    defaut: bool
    probabilite: float
    version_modele: str
    id_requete: str


@app.middleware("http")
async def identifier(request: Request, appel_suivant):
    """Donne un id a chaque requete et l'ecrit dans la reponse (en-tete X-Id-Requete)."""
    request.state.id_requete = uuid.uuid4().hex[:8]
    reponse = await appel_suivant(request)
    reponse.headers["X-Id-Requete"] = request.state.id_requete
    return reponse


@app.exception_handler(Exception)
async def erreur_interne(request: Request, exc: Exception):
    """PRATIQUE 6 : aucune trace renvoyee au client, le detail reste dans le journal."""
    rid = getattr(request.state, "id_requete", "-")
    journal.error("erreur id=%s type=%s", rid, type(exc).__name__)
    return JSONResponse(status_code=500, content={"detail": "erreur interne", "id_requete": rid})


schema_cle = APIKeyHeader(name="X-API-Key", auto_error=False)   # cle dans l'en-tete X-API-Key
echecs = defaultdict(deque)                          # heures des cles fausses, par IP
appels = defaultdict(deque)                          # heures des derniers appels, par cle


def _fenetre(file, maintenant):                      # on oublie ce qui a plus d'une minute
    while file and maintenant - file[0] > 60:
        file.popleft()
    return file


def verifier_cle(request: Request, cle: str | None = Security(schema_cle)):
    """PRATIQUE 2 : cle comparee a temps constant ; trop d'essais faux depuis une IP -> 429."""
    ip = request.client.host if request.client else "inconnue"
    maintenant = time.time()
    if len(_fenetre(echecs[ip], maintenant)) >= LIMITE_ECHECS:
        journal.warning("blocage id=%s motif=trop_de_cles_fausses", request.state.id_requete)
        raise HTTPException(status_code=429, detail="trop d'essais de cle, reessayez dans une minute")
    trouve = [nom for nom, vraie in CLES.items()
              if cle and secrets.compare_digest(cle.encode(), vraie.encode())]
    if not trouve:
        echecs[ip].append(maintenant)
        journal.warning("refus id=%s motif=cle_absente_ou_invalide", request.state.id_requete)
        raise HTTPException(status_code=401, detail="cle d'API absente ou invalide")
    request.state.client_api = trouve[0]              # "serveur" ou "mobile", pour le journal
    return cle


def limiter_debit(request: Request, cle: str = Depends(verifier_cle)):
    maintenant = time.time()
    fenetre = _fenetre(appels[cle], maintenant)
    if len(fenetre) >= LIMITE:
        journal.warning("blocage id=%s motif=limite_de_debit", request.state.id_requete)
        raise HTTPException(status_code=429, detail="trop de requetes, reessayez dans une minute")
    fenetre.append(maintenant)


@app.get("/health")
def health():
    return {"statut": "ok", "modele_charge": modele is not None,
            "version_service": VERSION_SERVICE, "hote": HOTE}


@app.get("/v1/model-info", dependencies=[Depends(limiter_debit)])
def model_info():
    return {"version_modele": VERSION_MODELE, "classe": FICHE["classe"], "run_id": FICHE["run_id"],
            "seuil": SEUIL, "variables": VARIABLES}


@app.post("/v1/predict", response_model=Prediction, dependencies=[Depends(limiter_debit)])
def predict(client: Client, request: Request):
    debut = time.perf_counter()
    X = pd.DataFrame([client.model_dump()])[VARIABLES]
    p = float(modele.predict_proba(X)[0, 1])
    rid = request.state.id_requete
    duree = (time.perf_counter() - debut) * 1000
    journal.info("prediction id=%s client=%s version=%s proba=%.4f defaut=%s duree_ms=%.1f",
                 rid, request.state.client_api, VERSION_MODELE, p, p >= SEUIL,
                 duree)                              # PRATIQUE 8 : aucune donnee client
    return Prediction(defaut=p >= SEUIL, probabilite=round(p, 4),
                      version_modele=VERSION_MODELE, id_requete=rid)
