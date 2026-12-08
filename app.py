import re
import sqlite3
from pathlib import Path
from fastapi import FastAPI, HTTPException, Query
from fastapi.responses import FileResponse
from pydantic import BaseModel
from db import add_compare_item, get_compare_items, get_products, insert_event_log

BASE_DIR = Path(__file__).resolve().parent
HTML_FILE = BASE_DIR / "nara_hei_prototype_final.html"

app = FastAPI(title="Nara Hei API")


class CompareCreateIn(BaseModel):
    product_id: str | None = None
    product_name: str
    category: str = "Все категории"
    price_label: str
    seller_name: str


class EventLogIn(BaseModel):
    timestamp: str | None = None
    actor_id: str = "u_tester_01"
    actor_role: str = "customer"
    session_id: str = "sess_local"
    action: str
    object_type: str
    object_id: str
    outcome: str = "success"
    changes: dict | list | str | int | float | bool | None = None
    resolution: str | None = None


@app.get("/")
def serve_prototype():
    if not HTML_FILE.exists():
        raise HTTPException(status_code=404, detail="HTML prototype not found")
    return FileResponse(HTML_FILE)


@app.get("/scenarios")
def list_scenarios():
    files = sorted(
        [p.name for p in BASE_DIR.glob("*.html") if p.name != HTML_FILE.name],
        reverse=True,
    )
    return {"scenarios": files}


@app.get("/scenario/{filename}")
def serve_scenario(filename: str):
    if not re.fullmatch(r"[A-Za-z0-9_.-]+\.html", filename):
        raise HTTPException(status_code=400, detail="Invalid filename")
    if filename == HTML_FILE.name:
        raise HTTPException(status_code=400, detail="Cannot open prototype as scenario")
    target = (BASE_DIR / filename).resolve()
    if target.parent != BASE_DIR.resolve() or not target.exists():
        raise HTTPException(status_code=404, detail="Scenario not found")
    return FileResponse(target, media_type="text/html; charset=utf-8")


@app.get("/api/products")
def api_products(category: str = Query("Все категории"), q: str = Query("")):
    return {"items": get_products(category=category, query=q)}


@app.get("/api/compare")
def api_get_compare():
    return {"items": get_compare_items()}


@app.post("/api/compare", status_code=201)
def api_add_compare(item: CompareCreateIn):
    try:
        created = add_compare_item(item.model_dump())
        return {"item": created}
    except sqlite3.IntegrityError as exc:
        if "COMPARE_LIMIT_EXCEEDED" in str(exc):
            raise HTTPException(status_code=409, detail="Максимум 5 товаров в списке сравнения")
        raise HTTPException(status_code=400, detail=str(exc))


@app.post("/api/logs", status_code=201)
def api_post_log(entry: EventLogIn):
    insert_event_log(entry.model_dump())
    return {"status": "logged"}