"""Esquemas Pydantic para Investigadores (lectura segura, sin password_hash)."""
from datetime import date

from pydantic import BaseModel, ConfigDict, EmailStr


class InvestigadorOut(BaseModel):
    """Representación pública de un investigador (nunca expone el hash)."""
    model_config = ConfigDict(from_attributes=True)

    id_investigador: int
    nombre: str
    apellido: str
    email: EmailStr
    rol: str
    institucion: str | None = None
    fecha_ingreso: date | None = None
    activo: bool
