"""Modelos Eventos y Evento_Participacion.

Eventos no tiene id_rama: la relación con un campo científico se deriva del
investigador que participa (Evento_Participacion → Investigador_Campo).
"""
from __future__ import annotations

from datetime import date

from sqlalchemy import Date, Enum, ForeignKey, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column

from app.database import Base

TIPOS_EVENTO = ("congreso", "seminario", "conferencia", "taller", "otro")
ROLES_EN_EVENTO = ("ponente", "asistente", "organizador")


class Evento(Base):
    __tablename__ = "Eventos"

    id_evento: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    nombre: Mapped[str] = mapped_column(String(300), nullable=False)
    tipo: Mapped[str] = mapped_column(Enum(*TIPOS_EVENTO, name="tipo_evento"))
    lugar: Mapped[str | None] = mapped_column(String(200), nullable=True)
    fecha_inicio: Mapped[date | None] = mapped_column(Date, nullable=True)
    fecha_fin: Mapped[date | None] = mapped_column(Date, nullable=True)
    url: Mapped[str | None] = mapped_column(Text, nullable=True)
    # Ruta de la imagen del evento (servida bajo /uploads/...). Columna agregada
    # por sql/alter_evento_foto.sql.
    foto: Mapped[str | None] = mapped_column(String(300), nullable=True)
    descripcion: Mapped[str | None] = mapped_column(Text, nullable=True)


class EventoParticipacion(Base):
    __tablename__ = "Evento_Participacion"

    id_participacion: Mapped[int] = mapped_column(
        Integer, primary_key=True, autoincrement=True
    )
    id_evento: Mapped[int] = mapped_column(
        Integer, ForeignKey("Eventos.id_evento"), nullable=False
    )
    id_investigador: Mapped[int] = mapped_column(
        Integer, ForeignKey("Investigadores.id_investigador"), nullable=False
    )
    id_paper: Mapped[int | None] = mapped_column(
        Integer, ForeignKey("Papers.id_paper"), nullable=True
    )
    rol_en_evento: Mapped[str] = mapped_column(
        Enum(*ROLES_EN_EVENTO, name="rol_en_evento")
    )
