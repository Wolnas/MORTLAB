"""Esquemas Pydantic del dashboard de un campo científico.

Cubre el resumen de conteos, proyectos (Metodo_Cientifico) con su equipo,
eventos, foro de semilleros y opiniones (Reviews sobre proyectos).
"""
from __future__ import annotations

from datetime import date, datetime

from pydantic import BaseModel, ConfigDict, Field


# ----- Resumen (5 tarjetas del dashboard) -----------------------------------

class ResumenCampoOut(BaseModel):
    """Conteos para las 5 secciones del dashboard del campo."""
    id_rama: int
    nombre_campo: str
    total_papers: int
    total_eventos: int
    mis_proyectos: int
    proyectos_foro: int
    total_fuentes: int


# ----- Equipo y proyectos (Metodo_Cientifico + Proyecto_Equipo) -------------

class MiembroEquipoOut(BaseModel):
    """Integrante de un equipo de proyecto."""
    id_investigador: int
    nombre_completo: str
    rol_en_equipo: str


class ProyectoOut(BaseModel):
    """Proyecto (Metodo_Cientifico) con su equipo."""
    id_metodo: int
    titulo: str
    descripcion: str | None = None
    fase_actual: str
    estado: str
    fecha_inicio: date | None = None
    fecha_actualizacion: datetime | None = None
    equipo: list[MiembroEquipoOut] = []


class ProyectoCreate(BaseModel):
    """Datos para crear un nuevo proyecto en el campo."""
    titulo: str = Field(min_length=1, max_length=300)
    descripcion: str | None = None


class InvitarRequest(BaseModel):
    """Invitación de un investigador existente al equipo del proyecto."""
    id_investigador: int


# ----- Eventos ---------------------------------------------------------------

class EventoOut(BaseModel):
    """Evento relacionado al campo (vía participación de sus investigadores)."""
    model_config = ConfigDict(from_attributes=True)

    id_evento: int
    nombre: str
    tipo: str
    lugar: str | None = None
    fecha_inicio: date | None = None
    fecha_fin: date | None = None
    url: str | None = None
    foto: str | None = None
    descripcion: str | None = None


class EventoCreate(BaseModel):
    """Datos para crear un evento (solo tutor/PI). El creador queda como organizador."""
    nombre: str = Field(min_length=1, max_length=300)
    tipo: str = "otro"  # congreso | seminario | conferencia | taller | otro
    lugar: str | None = Field(default=None, max_length=200)
    fecha_inicio: date | None = None
    fecha_fin: date | None = None
    url: str | None = None
    foto: str | None = Field(default=None, max_length=300)  # ruta devuelta por /uploads
    descripcion: str | None = None


# ----- Foro de semilleros (proyectos de otros equipos) ----------------------

class ForoProyectoOut(BaseModel):
    """Proyecto ajeno visible en el foro: título, equipo, fase y estado."""
    id_metodo: int
    titulo: str
    fase_actual: str
    estado: str
    equipo: list[str] = []  # nombres completos del equipo


# ----- Opiniones (Reviews sobre Metodo_Cientifico) --------------------------

class OpinionOut(BaseModel):
    """Review (comentario) sobre un proyecto, con datos de hilo y votos."""
    id_review: int
    id_investigador: int
    autor: str
    autor_foto: str | None = None
    id_review_padre: int | None = None
    comentario: str | None = None
    estado: str
    fecha: datetime | None = None
    votos: int = 0          # suma de votos (+1/-1)
    mi_voto: int = 0        # voto del usuario actual: 1, -1 o 0


class OpinarRequest(BaseModel):
    """Nuevo comentario en el foro. id_review_padre => respuesta a otro comentario.

    estado != 'pendiente' (dictamen) solo PI/tutor.
    """
    comentario: str | None = None
    estado: str = "pendiente"
    id_review_padre: int | None = None


class VotoRequest(BaseModel):
    """Voto sobre una review: 1 (a favor), -1 (en contra) o 0 (quitar voto)."""
    valor: int
