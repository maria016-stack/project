from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import HTMLResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
import pandas as pd
import json
from pathlib import Path

app = FastAPI(title="PayBench TZ")
app.mount("/static", StaticFiles(directory="static"), name="static")
templates = Jinja2Templates(directory="templates")

df = pd.read_csv("data/tanzania_payments_2026_enhanced.csv", parse_dates=["date"])
pri_table = pd.read_csv("models/pri_table.csv")
with open("models/model_metrics.json") as f:
    MODEL_METRICS = json.load(f)

print("PayBench TZ loaded successfully.")

COMPANIES = {
    "M-Pesa":       {"password": "mpesa123",   "color": "#00A651", "type": "Mobile Money"},
    "Tigo Pesa":    {"password": "tigo123",    "color": "#0099D6", "type": "Mobile Money"},
    "Airtel Money": {"password": "airtel123",  "color": "#FF0000", "type": "Mobile Money"},
    "Halopesa":     {"password": "halo123",    "color": "#F7941D", "type": "Mobile Money"},
    "Azam Pesa":    {"password": "azam123",    "color": "#8B0000", "type": "Mobile Money"},
    "NMB Bank":     {"password": "nmb123",     "color": "#004B8D", "type": "Bank"},
    "CRDB Bank":    {"password": "crdb123",    "color": "#006633", "type": "Bank"},
    "NBC Bank":     {"password": "nbc123",     "color": "#C8102E", "type": "Bank"},
}

def platform_kpis(platform: str) -> dict:
    p   = df[df["platform"] == platform].copy()
    ind = df.copy()

    total          = len(p)
    success_rate   = round((p["status"] == "Success").mean() * 100, 2)
    avg_speed      = round(p["speed_seconds"].mean(), 2)
    avg_fee        = round(p["fee_percentage"].mean(), 2)
    avg_rating     = round(p["user_rating"].mean(), 2)
    avg_efficiency = round(p["efficiency_score"].mean(), 2)
    avg_fraud      = round(p["Fraud_Risk"].mean(), 2)
    total_vol      = int(p["amount_tzs"].sum())

    industry = {
        "success_rate":   round((ind["status"] == "Success").mean() * 100, 2),
        "avg_speed":      round(ind["speed_seconds"].mean(), 2),
        "avg_fee":        round(ind["fee_percentage"].mean(), 2),
        "avg_rating":     round(ind["user_rating"].mean(), 2),
        "avg_efficiency": round(ind["efficiency_score"].mean(), 2),
        "avg_fraud":      round(ind["Fraud_Risk"].mean(), 2),
    }

    ind_success_by_platform = ind.groupby("platform")["status"].apply(
        lambda x: (x == "Success").mean() * 100
    )
    ranks = {}
    for metric, ascending in [
        ("success_rate", False), ("speed_seconds", True),
        ("fee_percentage", True), ("efficiency_score", False)
    ]:
        vals = ind_success_by_platform if metric == "success_rate" else ind.groupby("platform")[metric].mean()
        sorted_vals = vals.sort_values(ascending=ascending)
        rank = list(sorted_vals.index).index(platform) + 1
        ranks[metric] = {"rank": rank, "total": len(COMPANIES)}

    p["is_high_fraud"] = (p["Fraud_Risk"] > 15).astype(int)
    p["is_failed"]     = (p["status"] == "Failed").astype(int)
    p["month"]         = p["date"].dt.to_period("M").astype(str)

    monthly = p.groupby("month").agg(
        success_rate=("status",        lambda x: round((x == "Success").mean() * 100, 1)),
        avg_speed=("speed_seconds",    lambda x: round(x.mean(), 1)),
        transactions=("transaction_id","count"),
        efficiency=("efficiency_score",lambda x: round(x.mean(), 1)),
        fraud_pct=("is_high_fraud",    lambda x: round(x.mean() * 100, 1)),
        failure_pct=("is_failed",      lambda x: round(x.mean() * 100, 1)),
    ).reset_index().tail(6)

    fraud_low  = int((p["Fraud_Risk"] < 5).sum())
    fraud_med  = int(((p["Fraud_Risk"] >= 5) & (p["Fraud_Risk"] < 15)).sum())
    fraud_high = int((p["Fraud_Risk"] >= 15).sum())

    region_perf = p.groupby("region").agg(
        success_rate=("status",        lambda x: round((x == "Success").mean() * 100, 1)),
        transactions=("transaction_id","count"),
    ).sort_values("transactions", ascending=False).head(8).reset_index()

    tx_types = p["transaction_type"].value_counts().head(5)

    comp = ind.groupby("platform").agg(
        success_rate=("status",        lambda x: round((x == "Success").mean() * 100, 1)),
        avg_speed=("speed_seconds",    lambda x: round(x.mean(), 1)),
        avg_fee=("fee_percentage",     lambda x: round(x.mean(), 2)),
        efficiency=("efficiency_score",lambda x: round(x.mean(), 1)),
    ).reset_index()

    failed = p[p["status"] == "Failed"]["failure_reason"].value_counts().head(5)

    my_pri    = pri_table[pri_table["platform"] == platform].iloc[0]
    pri_rank  = int(my_pri["Rank"])
    pri_score = float(my_pri["PRI"])
    pri_json  = pri_table[[
        "Rank", "platform", "PRI", "success_rate",
        "avg_efficiency", "speed_score", "cost_score", "safety_score"
    ]].round(2).to_dict(orient="records")

    return {
        "platform":              platform,
        "color":                 COMPANIES[platform]["color"],
        "type":                  COMPANIES[platform]["type"],
        "total_transactions":    total,
        "total_volume_tzs":      total_vol,
        "success_rate":          success_rate,
        "avg_speed":             avg_speed,
        "avg_fee":               avg_fee,
        "avg_rating":            avg_rating,
        "avg_efficiency":        avg_efficiency,
        "avg_fraud":             avg_fraud,
        "industry":              industry,
        "ranks":                 ranks,
        "monthly_trend":         monthly.to_dict(orient="records"),
        "fraud":                 {"low": fraud_low, "medium": fraud_med, "high": fraud_high},
        "region_performance":    region_perf.to_dict(orient="records"),
        "transaction_types":     tx_types.to_dict(),
        "failure_reasons":       failed.to_dict(),
        "competitor_comparison": comp.to_dict(orient="records"),
        "pri_rank":              pri_rank,
        "pri_score":             pri_score,
        "pri_table":             pri_json,
        "model_metrics":         MODEL_METRICS,
    }

@app.get("/", response_class=HTMLResponse)
async def login_page(request: Request):
    return templates.TemplateResponse(request=request, name="login.html")

@app.post("/login")
async def login(request: Request):
    body     = await request.json()
    platform = body.get("platform", "").strip()
    password = body.get("password", "").strip()
    if platform not in COMPANIES:
        raise HTTPException(status_code=401, detail="Unknown platform")
    if COMPANIES[platform]["password"] != password:
        raise HTTPException(status_code=401, detail="Wrong password")
    return {"success": True, "platform": platform, "color": COMPANIES[platform]["color"]}

@app.get("/dashboard", response_class=HTMLResponse)
async def dashboard_page(request: Request):
    return templates.TemplateResponse(request=request, name="dashboard.html")

@app.get("/api/kpis/{platform:path}")
async def get_kpis(platform: str):
    platform = platform.replace("-", " ")
    if platform not in COMPANIES:
        raise HTTPException(status_code=404, detail="Platform not found")
    return JSONResponse(content=platform_kpis(platform))
