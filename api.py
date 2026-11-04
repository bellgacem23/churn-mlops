"""API de prédiction du churn (TP4).

NB : si vous avez déjà un api.py du TP3, gardez-le et ne modifiez que les deux
endroits marqués "TP4" (lecture de APP_VERSION + route /health).
Cette version est une base générique : /predict accepte un JSON {colonne: valeur}.
"""
import json
import os

import joblib
import pandas as pd
from fastapi import FastAPI, HTTPException

APP_VERSION = os.getenv("APP_VERSION", "dev")          # <-- TP4 (1/2)

model = joblib.load("model.joblib")
expected_columns = joblib.load("expected_columns.joblib")
with open("best_run.json", encoding="utf-8") as f:
    best_run = json.load(f)

app = FastAPI(title="Churn API", version=APP_VERSION)


@app.get("/health")                                     # <-- TP4 (2/2)
def health():
    return {"status": "ok", "version": APP_VERSION,
            "modele": best_run["run_name"], "f1": best_run["f1"]}


@app.post("/predict")
def predict(client: dict):
    try:
        X = pd.get_dummies(pd.DataFrame([client]))
        X = X.reindex(columns=expected_columns, fill_value=0)
        proba = float(model.predict_proba(X)[0][1])
    except Exception as e:
        raise HTTPException(status_code=422, detail=str(e))
    return {"churn": int(proba >= 0.5), "probabilite": round(proba, 4)}
