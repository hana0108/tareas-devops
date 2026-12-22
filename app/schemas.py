"""Esquemas Pydantic: validan lo que entra y definen lo que sale."""

from datetime import datetime
from typing import Annotated

from pydantic import BaseModel, ConfigDict, Field, StringConstraints, model_validator

Titulo = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=120)]


class TareaCrear(BaseModel):
    titulo: Titulo
    descripcion: str | None = Field(default=None, max_length=2000)
    completada: bool = False


class TareaActualizar(BaseModel):
    """Para PATCH: todos los campos son opcionales."""

    titulo: Titulo | None = None
    descripcion: str | None = Field(default=None, max_length=2000)
    completada: bool | None = None

    @model_validator(mode="after")
    def sin_nulos_en_obligatorios(self) -> "TareaActualizar":
        for campo in ("titulo", "completada"):
            if campo in self.model_fields_set and getattr(self, campo) is None:
                raise ValueError(f"'{campo}' no puede ser null")
        return self


class TareaLeer(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    titulo: str
    descripcion: str | None
    completada: bool
    creada_en: datetime
    actualizada_en: datetime
