"""Esquemas Pydantic para ramas científicas y campos del investigador."""
from pydantic import BaseModel, ConfigDict


class RamaOut(BaseModel):
    """Representación pública de una rama científica."""
    model_config = ConfigDict(from_attributes=True)

    id_rama: int
    nombre: str
    nivel: int | None = None


class CampoSelectionRequest(BaseModel):
    """Selección de campo enviada por el frontend (solo el id de la rama)."""
    id_rama: int


class MisCamposOut(BaseModel):
    """Campos asignados al investigador autenticado."""
    has_campos: bool
    campos: list[RamaOut]
