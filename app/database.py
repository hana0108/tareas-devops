"""Conexión a PostgreSQL y sesiones de base de datos."""

import logging
import time
from collections.abc import Iterator
from functools import lru_cache
from typing import Annotated

from fastapi import Depends
from sqlalchemy import create_engine, text
from sqlalchemy.engine import Engine
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import DeclarativeBase, Session, sessionmaker

from app.config import get_settings

logger = logging.getLogger("tareas.database")


class Base(DeclarativeBase):
    """Clase base de la que heredan todos los modelos."""


@lru_cache
def get_engine() -> Engine:
    # pool_pre_ping comprueba que la conexión sigue viva antes de usarla.
    return create_engine(get_settings().database_url(), pool_pre_ping=True)


@lru_cache
def get_sessionmaker() -> sessionmaker[Session]:
    return sessionmaker(bind=get_engine(), autoflush=False, expire_on_commit=False)


def get_db() -> Iterator[Session]:
    """Dependencia de FastAPI: entrega una sesión y la cierra al terminar."""
    db = get_sessionmaker()()
    try:
        yield db
    finally:
        db.close()


SesionDB = Annotated[Session, Depends(get_db)]
"""Tipo reutilizable: "una sesión de base de datos entregada por FastAPI"."""


def init_db(intentos: int = 30, espera: float = 2.0) -> None:
    """Espera a que PostgreSQL responda y crea las tablas si no existen.

    En Docker y Kubernetes la base de datos puede tardar unos segundos en
    arrancar, así que reintentamos en vez de fallar a la primera.
    """
    from app import models  # noqa: F401  (registra los modelos en Base)

    for intento in range(1, intentos + 1):
        try:
            with get_engine().connect() as conexion:
                conexion.execute(text("SELECT 1"))
            Base.metadata.create_all(get_engine())
            logger.info("Base de datos lista (intento %s)", intento)
            return
        except SQLAlchemyError as error:
            # Mostramos solo la primera línea del error: suele indicar la causa
            # (contraseña incorrecta, host desconocido, conexión rechazada...).
            causa = str(error).strip().splitlines()[0] if str(error).strip() else ""
            logger.warning(
                "Base de datos no disponible (intento %s/%s): %s - %s",
                intento,
                intentos,
                error.__class__.__name__,
                causa,
            )
            time.sleep(espera)
    raise RuntimeError("No fue posible conectar con la base de datos")
