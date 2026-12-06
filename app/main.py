"""FastAPI app: serves the recommendation API and the single-page UI."""
from __future__ import annotations
from pathlib import Path

from fastapi import FastAPI, Query
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

from .catalog import load_catalog
from .recommender import Recommender

ROOT = Path(__file__).resolve().parent.parent
app = FastAPI(title="Occasion-Based Product Recommender")
engine = Recommender(load_catalog(ROOT / "data" / "products.json"))


@app.get("/api/recommend")
def recommend(occasion: str = Query(..., min_length=1), limit: int = Query(12, ge=1, le=50)):
    return engine.recommend(occasion.strip(), limit)


@app.get("/api/health")
def health():
    return {"status": "ok", "products": len(engine.products)}


@app.get("/")
def index():
    return FileResponse(ROOT / "static" / "index.html")


app.mount("/static", StaticFiles(directory=ROOT / "static"), name="static")
