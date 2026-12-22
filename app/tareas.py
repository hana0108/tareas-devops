"""Endpoints CRUD de tareas."""

from typing import Annotated

from fastapi import APIRouter, HTTPException, Query, Response, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.database import SesionDB
from app.models import Tarea
from app.schemas import TareaActualizar, TareaCrear, TareaLeer

router = APIRouter(prefix="/tareas", tags=["tareas"])


def obtener_o_404(db: Session, tarea_id: int) -> Tarea:
    tarea = db.get(Tarea, tarea_id)
    if tarea is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, f"La tarea {tarea_id} no existe")
    return tarea


@router.post("", response_model=TareaLeer, status_code=status.HTTP_201_CREATED)
def crear_tarea(datos: TareaCrear, db: SesionDB) -> Tarea:
    tarea = Tarea(**datos.model_dump())
    db.add(tarea)
    db.commit()
    return tarea


@router.get("", response_model=list[TareaLeer])
def listar_tareas(
    db: SesionDB,
    saltar: Annotated[int, Query(ge=0)] = 0,
    limite: Annotated[int, Query(ge=1, le=500)] = 100,
) -> list[Tarea]:
    consulta = select(Tarea).order_by(Tarea.id).offset(saltar).limit(limite)
    return list(db.scalars(consulta))


@router.get("/{tarea_id}", response_model=TareaLeer)
def consultar_tarea(tarea_id: int, db: SesionDB) -> Tarea:
    return obtener_o_404(db, tarea_id)


@router.put("/{tarea_id}", response_model=TareaLeer)
def reemplazar_tarea(tarea_id: int, datos: TareaCrear, db: SesionDB) -> Tarea:
    """Reemplaza todos los campos de la tarea."""
    tarea = obtener_o_404(db, tarea_id)
    for campo, valor in datos.model_dump().items():
        setattr(tarea, campo, valor)
    db.commit()
    return tarea


@router.patch("/{tarea_id}", response_model=TareaLeer)
def modificar_tarea(tarea_id: int, datos: TareaActualizar, db: SesionDB) -> Tarea:
    """Modifica solo los campos enviados."""
    tarea = obtener_o_404(db, tarea_id)
    for campo, valor in datos.model_dump(exclude_unset=True).items():
        setattr(tarea, campo, valor)
    db.commit()
    return tarea


@router.delete("/{tarea_id}", status_code=status.HTTP_204_NO_CONTENT)
def eliminar_tarea(tarea_id: int, db: SesionDB) -> Response:
    tarea = obtener_o_404(db, tarea_id)
    db.delete(tarea)
    db.commit()
    return Response(status_code=status.HTTP_204_NO_CONTENT)
