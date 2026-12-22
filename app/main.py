"""Punto de entrada de la API."""

import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from sqlalchemy import text
from sqlalchemy.exc import SQLAlchemyError

from app import tareas
from app.config import get_settings
from app.database import SesionDB, init_db

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(name)s: %(message)s")
logger = logging.getLogger("tareas.main")


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Se ejecuta una vez al arrancar la aplicación.
    init_db()
    yield


app = FastAPI(title="API de Tareas", version=get_settings().app_version, lifespan=lifespan)
app.include_router(tareas.router)


@app.exception_handler(SQLAlchemyError)
async def error_de_base_de_datos(request: Request, error: SQLAlchemyError) -> JSONResponse:
    logger.exception("Error de base de datos en %s %s", request.method, request.url.path)
    return JSONResponse(status_code=503, content={"detail": "Base de datos no disponible"})


@app.get("/salud", tags=["salud"])
def salud() -> dict[str, str]:
    """Liveness: el proceso está vivo. No consulta la base de datos."""
    return {"estado": "ok"}


@app.get("/listo", tags=["salud"])
def listo(db: SesionDB) -> dict[str, str]:
    """Readiness: la aplicación puede atender peticiones (la base responde)."""
    db.execute(text("SELECT 1"))
    return {"estado": "listo"}


@app.get("/version", tags=["salud"])
def version() -> dict[str, str]:
    return {"version": get_settings().app_version}
