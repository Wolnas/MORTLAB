"""Esquemas Pydantic para la bibliografía centralizada (Fuentes)."""
from __future__ import annotations

from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


class FuenteOut(BaseModel):
    """Entrada bibliográfica."""
    model_config = ConfigDict(from_attributes=True)

    id_fuente: int
    titulo: str
    tipo: str
    autores: str | None = None
    editorial: str | None = None
    anio: int | None = None
    isbn: str | None = None
    url: str | None = None
    archivo: str | None = None
    descripcion: str | None = None
    fecha_subida: datetime | None = None


class FuenteCreate(BaseModel):
    """Nueva fuente. archivo = ruta de /uploads/archivo; o un url."""
    titulo: str = Field(min_length=1, max_length=300)
    tipo: str = "otro"  # libro | articulo | sitio_web | tesis | revista | otro
    autores: str | None = None
    editorial: str | None = Field(default=None, max_length=200)
    anio: int | None = None
    isbn: str | None = Field(default=None, max_length=20)
    url: str | None = None
    archivo: str | None = Field(default=None, max_length=300)
    descripcion: str | None = None
