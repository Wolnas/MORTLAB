"""Modelo Reviews (genérico): opinión sobre un Paper o un Metodo_Cientifico.

id_paper e id_metodo son mutuamente excluyentes (CHECK en la base): exactamente
uno de los dos va informado, el otro queda NULL.
"""
from __future__ import annotations

from datetime import datetime

from sqlalchemy import DateTime, Enum, ForeignKey, Integer, Text
from sqlalchemy.orm import Mapped, mapped_column

from app.database import Base

ESTADOS_REVIEW = ("pendiente", "aprobado", "con_observaciones", "rechazado")


class Review(Base):
    __tablename__ = "Reviews"

    id_review: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    id_paper: Mapped[int | None] = mapped_column(
        Integer, ForeignKey("Papers.id_paper"), nullable=True
    )
    id_metodo: Mapped[int | None] = mapped_column(
        Integer, ForeignKey("Metodo_Cientifico.id_metodo"), nullable=True
    )
    id_investigador: Mapped[int] = mapped_column(
        Integer, ForeignKey("Investigadores.id_investigador"), nullable=False
    )
    # Hilo: si está informado, esta review es respuesta de otra (comentario anidado).
    id_review_padre: Mapped[int | None] = mapped_column(
        Integer, ForeignKey("Reviews.id_review"), nullable=True
    )
    comentario: Mapped[str | None] = mapped_column(Text, nullable=True)
    estado: Mapped[str] = mapped_column(
        Enum(*ESTADOS_REVIEW, name="estado_review"), default="pendiente"
    )
    fecha: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
