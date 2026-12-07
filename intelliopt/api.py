"""FastAPI prediction, audit trail, simple auto-refresh dashboard."""
from functools import lru_cache
from pathlib import Path
from uuid import uuid4

import joblib
import pandas as pd
from fastapi import FastAPI, HTTPException
from fastapi.responses import HTMLResponse
from pydantic import BaseModel, Field

from .model import MODEL_PATH
from .policy import recommend
from .simulator import FEATURES
from .storage import latest, store

app = FastAPI(title="O-RAN IntelliOpt — simulation prototype", version="0.1.0")

class Telemetry(BaseModel):
    request_id: str | None = None
    cell_id: str = Field(min_length=1, max_length=50)
    active_users: int = Field(ge=0)
    prb_utilization: float = Field(ge=0, le=100)
    rsrp_dbm: float = Field(ge=-160, le=-20)
    latency_ms: float = Field(ge=0)
    throughput_mbps: float = Field(ge=0)
    source: str = "synthetic"

@lru_cache(maxsize=1)
def get_model():
    if not MODEL_PATH.exists():
        raise RuntimeError("Model missing; run python -m intelliopt.model first")
    return joblib.load(MODEL_PATH)["estimator"]

@app.get("/health")
def health():
    return {"status": "ok", "model_ready": MODEL_PATH.exists(), "e2_connected": False, "a1_connected": False}

@app.post("/predict")
def predict(item: Telemetry):
    if item.source != "synthetic":
        raise HTTPException(400, "Only synthetic input is supported by this baseline model")
    model = get_model()
    values = item.model_dump()
    frame = pd.DataFrame([{name: values[name] for name in FEATURES}], columns=FEATURES)
    probability = float(model.predict_proba(frame)[0, 1])
    decision = recommend(probability, item.prb_utilization)
    request_id = item.request_id or str(uuid4())
    obs_id = store(request_id, item.cell_id, item.source, probability, decision, values)
    return {"observation_id": obs_id, "request_id": request_id, "cell_id": item.cell_id,
            "congestion_probability": round(probability, 4), "recommendation": decision,
            "execution": "RECOMMENDATION_ONLY", "ric_connected": False}

@app.get("/observations")
def observations(limit: int = 20):
    if limit < 1 or limit > 100:
        raise HTTPException(422, "limit must be between 1 and 100")
    return latest(limit)

@app.get("/", response_class=HTMLResponse)
def dashboard():
    return """<!doctype html><html lang='en'><meta charset='utf-8'><meta name='viewport' content='width=device-width,initial-scale=1'>
<title>O-RAN IntelliOpt</title><style>body{font-family:system-ui;background:#101820;color:#e9f5f5;max-width:1000px;margin:50px auto;padding:0 20px}h1{font-size:32px}small{color:#a4c4c7}a{color:#80d9de}table{width:100%;border-collapse:collapse;margin-top:20px}td,th{padding:12px;border-bottom:1px solid #335057;text-align:left}strong{color:#9ae3ca}.card{background:#1a2b33;padding:22px;border-radius:14px}</style>
<h1>O-RAN IntelliOpt</h1><p>AI-powered simulated RAN telemetry analysis <strong>— demonstration only</strong></p><div class='card'><h2>Latest predictions</h2><small>Refreshes every 3 seconds · simulated telemetry · no E2 or A1 connection</small><table><thead><tr><th>Cell</th><th>Congestion Risk</th><th>Policy</th><th>Source</th></tr></thead><tbody id='rows'></tbody></table></div><p><a href='/docs'>API documentation</a> · <a href='/health'>System status</a></p>
<script>async function refresh(){try{const r=await fetch('/observations?limit=20');const a=await r.json();document.getElementById('rows').innerHTML=a.map(x=>`<tr><td>${x.cell_id}</td><td>${(100*x.probability).toFixed(1)}%</td><td>${x.policy.action}</td><td>${x.source}</td></tr>`).join('')}catch(e){}}refresh();setInterval(refresh,3000)</script></html>"""
