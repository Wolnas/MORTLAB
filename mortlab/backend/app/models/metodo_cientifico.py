"""Modelos Metodo_Cientifico (en la app: "Proyecto") y su tabla de equipo.

Proyecto_Equipo permite que varios investigadores formen equipo en un mismo
Metodo_Cientifico (uno 'lider', el resto 'miembro').
"""
from __future__ import annotations

from datetime import date, datetime

from sqlalchemy import DateTime, Enum, ForeignKey, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column

from app.database import Base

FASES_METODO = ("observacion", "hipotesis", "experimento", "resultados", "conclusion")
ESTADOS_METODO = ("en_curso", "pausado", "completado")
ROLES_EN_EQUIPO = ("lider", "miembro")


class MetodoCientifico(Base):
    __tablename__ = "Metodo_Cientifico"

    id_metodo: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    id_rama: Mapped[int] = mapped_column(
        Integer, ForeignKey("Ramas_Cientificas.id_rama"), nullable=False
    )
    id_investigador: Mapped[int] = mapped_column(
        Integer, ForeignKey("Investigadores.id_investigador"), nullable=False
    )
    titulo: Mapped[str] = mapped_column(String(300), nullable=False)
    descripcion: Mapped[str | None] = mapped_column(Text, nullable=True)
    fase_actual: Mapped[str] = mapped_column(
        Enum(*FASES_METODO, name="fase_metodo"), default="observacion"
    )
    estado: Mapped[str] = mapped_column(
        Enum(*ESTADOS_METODO, name="estado_metodo"), default="en_curso"
    )
    fecha_inicio: Mapped[date | None] = mapped_column(nullable=True)
    fecha_actualizacion: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)


class ProyectoEquipo(Base):
    __tablename__ = "Proyecto_Equipo"

    id_metodo: Mapped[int] = mapped_column(
        Integer, ForeignKey("Metodo_Cientifico.id_metodo"), primary_key=True
    )
    id_investigador: Mapped[int] = mapped_column(
        Integer, ForeignKey("Investigadores.id_investigador"), primary_key=True
    )
    rol_en_equipo: Mapped[str] = mapped_column(
        Enum(*ROLES_EN_EQUIPO, name="rol_en_equipo"), default="miembro"
    )
    fecha_union: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
