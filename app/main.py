from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from app.config import APP_NAME
from app.database import Base, engine
from app.api.health import router as health_router
from app.api.emails import router as email_router

Base.metadata.create_all(bind=engine)

app = FastAPI(
    title=APP_NAME,
    description="A LangGraph-based intelligent customer support email agent",
    version="0.1.0"
)

app.mount("/static", StaticFiles(directory="app/static"), name="static")

app.include_router(health_router)
app.include_router(email_router)