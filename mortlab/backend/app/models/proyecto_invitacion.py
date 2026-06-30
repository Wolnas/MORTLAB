"""Modelo Proyecto_Invitaciones: invitaciones pendientes para unirse a un equipo."""
from __future__ import annotations

from datetime import datetime

from sqlalchemy import DateTime, Enum, ForeignKey, Integer
from sqlalchemy.orm import Mapped, mapped_column

from app.database import Base

ESTADOS_INVITACION = ("pendiente", "aceptada", "rechazada")


class ProyectoInvitacion(Base):
    __tablename__ = "Proyecto_Invitaciones"

    id_invitacion: Mapped[int] = mapped_column(
        Integer, primary_key=True, autoincrement=True
    )
    id_metodo: Mapped[int] = mapped_column(
        Integer, ForeignKey("Metodo_Cientifico.id_metodo"), nullable=False
    )
    id_investigador: Mapped[int] = mapped_column(
        Integer, ForeignKey("Investigadores.id_investigador"), nullable=False
    )  # invitado
    id_invitador: Mapped[int] = mapped_column(
        Integer, ForeignKey("Investigadores.id_investigador"), nullable=False
    )  # quien envía la invitación
    estado: Mapped[str] = mapped_column(
        Enum(*ESTADOS_INVITACION, name="estado_invitacion"), default="pendiente"
    )
    fecha: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
