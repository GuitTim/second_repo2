import uvicorn
from fastapi import FastAPI
from fastapi.responses import RedirectResponse
from fastapi.staticfiles import StaticFiles

from database.connection import Settings
from routes.events import event_router
from routes.ui import ui_router
from routes.users import user_router

app = FastAPI(title="API планировщика (MongoDB + Jinja2)", version="2.1.0")
settings = Settings()

app.mount("/static", StaticFiles(directory="static"), name="static")

app.include_router(user_router, prefix="/user")
app.include_router(event_router, prefix="/event")
app.include_router(ui_router, prefix="/ui")


@app.on_event("startup")
async def init_db():
    await settings.initialize_database()


@app.get("/")
async def home():
    return RedirectResponse(url="/ui/events")


if __name__ == "__main__":
    uvicorn.run("main:app", host="0.0.0.0", port=8080, reload=True)