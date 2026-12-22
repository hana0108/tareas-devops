"""Configuración compartida de las pruebas.

Usamos SQLite en memoria para que las pruebas sean rápidas y no necesiten
PostgreSQL. La lógica de la API es la misma.
"""

import os

os.environ.setdefault("POSTGRES_PASSWORD", "solo-para-pruebas")

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app import models  # noqa: F401
from app.database import Base, get_db
from app.main import app


@pytest.fixture()
def client():
    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    Base.metadata.create_all(engine)
    TestingSession = sessionmaker(bind=engine, autoflush=False, expire_on_commit=False)

    def get_db_de_prueba():
        db = TestingSession()
        try:
            yield db
        finally:
            db.close()

    app.dependency_overrides[get_db] = get_db_de_prueba
    # Sin "with": no se ejecuta el lifespan, así que no se conecta a PostgreSQL.
    yield TestClient(app)
    app.dependency_overrides.clear()
    engine.dispose()
