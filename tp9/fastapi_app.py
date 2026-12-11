"""TP9 partie A : le meme service en FastAPI, avec un schema d'entree (types seulement)."""
import joblib
import pandas as pd
from fastapi import FastAPI
from pydantic import BaseModel

app = FastAPI(title="API CreditGuard (partie A)")
modele = joblib.load("models/model_production.pkl")            # charge une seule fois
VARIABLES = list(modele.feature_names_in_)


class Client(BaseModel):                                        # le schema d'entree
    LIMIT_BAL: int
    SEX: int
    EDUCATION: int
    MARRIAGE: int
    AGE: int
    PAY_0: int
    PAY_2: int
    PAY_3: int
    PAY_4: int
    PAY_5: int
    PAY_6: int
    BILL_AMT1: int
    BILL_AMT2: int
    BILL_AMT3: int
    BILL_AMT4: int
    BILL_AMT5: int
    BILL_AMT6: int
    PAY_AMT1: int
    PAY_AMT2: int
    PAY_AMT3: int
    PAY_AMT4: int
    PAY_AMT5: int
    PAY_AMT6: int


@app.get("/health")
def health():
    return {"statut": "ok"}


@app.post("/predict")
def predict(c: Client):
    X = pd.DataFrame([c.model_dump()])[VARIABLES]
    p = float(modele.predict_proba(X)[0, 1])
    return {"defaut": p >= 0.3, "probabilite": round(p, 4)}
