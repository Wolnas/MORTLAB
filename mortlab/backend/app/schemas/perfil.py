"""Esquemas Pydantic para el perfil del investigador (hoja de vida)."""
from __future__ import annotations

from pydantic import BaseModel

from app.schemas.rama import RamaOut


class PerfilOut(BaseModel):
    """Perfil público de un investigador."""
    id_investigador: int
    nombre: str
    apellido: str
    rol: str
    institucion: str | None = None
    foto_perfil: str | None = None
    bio: str | None = None
    cv_archivo: str | None = None
    campos: list[RamaOut] = []
    es_mio: bool = False


class PerfilUpdate(BaseModel):
    """Campos editables del propio perfil (todos opcionales)."""
    bio: str | None = None
    foto_perfil: str | None = None
    cv_archivo: str | None = None
