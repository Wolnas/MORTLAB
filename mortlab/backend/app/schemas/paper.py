"""Esquemas Pydantic para la sección de Papers (subida, listado, detalle, revisión)."""
from __future__ import annotations

from datetime import date, datetime

from pydantic import BaseModel, ConfigDict, Field


class PaperCreate(BaseModel):
    """Datos para subir un paper. id_investigador se toma del JWT, nunca del body."""
    titulo: str = Field(min_length=1, max_length=300)
    resumen: str | None = None
    autores: str | None = None
    doi: str | None = Field(default=None, max_length=150)
    url: str | None = None
    archivo: str | None = Field(default=None, max_length=300)
    fecha_publicacion: date | None = None


class PaperOut(BaseModel):
    """Item de la lista de papers (id_rama permite enlazar al detalle del campo)."""
    model_config = ConfigDict(from_attributes=True)

    id_paper: int
    id_rama: int
    titulo: str
    autores: str | None = None
    fecha_publicacion: date | None = None
    estado_publicacion: str


class PaperReviewOut(BaseModel):
    """Review (dictamen) asociada a un paper."""
    id_review: int
    id_investigador: int
    autor: str
    comentario: str | None = None
    estado: str
    fecha: datetime | None = None


class PaperDetailOut(BaseModel):
    """Detalle completo de un paper, con sus reviews si el usuario puede verlas."""
    id_paper: int
    id_rama: int
    id_investigador: int
    titulo: str
    resumen: str | None = None
    autores: str | None = None
    doi: str | None = None
    url: str | None = None
    archivo: str | None = None
    fecha_publicacion: date | None = None
    fecha_subida: datetime | None = None
    estado_publicacion: str
    puede_revisar: bool = False  # tutor/PI sobre un paper pendiente
    reviews: list[PaperReviewOut] = []


class RevisarPaperRequest(BaseModel):
    """Dictamen de un tutor/PI sobre un paper."""
    comentario: str | None = None
    estado: str  # aprobado | con_observaciones | rechazado
