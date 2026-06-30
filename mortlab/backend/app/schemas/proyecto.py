"""Esquemas del espacio de trabajo de un proyecto: detalle, documentos, invitaciones."""
from __future__ import annotations

from datetime import date, datetime

from pydantic import BaseModel, ConfigDict, Field

from app.schemas.campo import MiembroEquipoOut


class ProyectoDetailOut(BaseModel):
    """Detalle de un proyecto para su espacio de trabajo (solo el equipo lo ve)."""
    id_metodo: int
    id_rama: int
    titulo: str
    descripcion: str | None = None
    fase_actual: str
    estado: str
    fecha_inicio: date | None = None
    fecha_actualizacion: datetime | None = None
    equipo: list[MiembroEquipoOut] = []
    soy_lider: bool = False


class ProyectoUpdate(BaseModel):
    """Actualiza fase/estado del proyecto cuando hay avances (solo líder)."""
    fase_actual: str | None = None
    estado: str | None = None


# ----- Documentos / datasets / avances (Metodo_Documentos) ------------------

class DocumentoOut(BaseModel):
    """Documento del proyecto."""
    model_config = ConfigDict(from_attributes=True)

    id_documento: int
    id_metodo: int
    titulo: str
    descripcion: str | None = None
    tipo: str
    archivo: str | None = None
    url: str | None = None
    fecha_subida: datetime | None = None


class DocumentoCreate(BaseModel):
    """Nuevo documento. archivo = ruta devuelta por /uploads/archivo; o un url."""
    titulo: str = Field(min_length=1, max_length=300)
    descripcion: str | None = None
    tipo: str = "documento"
    archivo: str | None = Field(default=None, max_length=300)
    url: str | None = None


# ----- Invitaciones (campana) ----------------------------------------------

class CandidatoOut(BaseModel):
    """Investigador del campo que puede ser invitado al proyecto."""
    id_investigador: int
    nombre_completo: str
    rol: str


class InvitacionOut(BaseModel):
    """Invitación pendiente mostrada en la campana del invitado."""
    id_invitacion: int
    id_metodo: int
    titulo_proyecto: str
    invitador: str
    fecha: datetime | None = None
