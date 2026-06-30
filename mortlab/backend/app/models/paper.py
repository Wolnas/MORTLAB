"""Modelo Papers (investigaciones formales asociadas a una rama científica)."""
from __future__ import annotations

from datetime import date, datetime

from sqlalchemy import DateTime, Enum, ForeignKey, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column

from app.database import Base

ESTADOS_PUBLICACION = ("pendiente", "publicado", "rechazado")


class Paper(Base):
    __tablename__ = "Papers"

    id_paper: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    id_rama: Mapped[int] = mapped_column(
        Integer, ForeignKey("Ramas_Cientificas.id_rama"), nullable=False
    )
    id_investigador: Mapped[int] = mapped_column(
        Integer, ForeignKey("Investigadores.id_investigador"), nullable=False
    )
    titulo: Mapped[str] = mapped_column(String(300), nullable=False)
    resumen: Mapped[str | None] = mapped_column(Text, nullable=True)
    autores: Mapped[str | None] = mapped_column(Text, nullable=True)
    doi: Mapped[str | None] = mapped_column(String(150), nullable=True)
    url: Mapped[str | None] = mapped_column(Text, nullable=True)
    archivo: Mapped[str | None] = mapped_column(String(300), nullable=True)
    fecha_publicacion: Mapped[date | None] = mapped_column(nullable=True)
    fecha_subida: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
    # Columna agregada por el script SQL del flujo de publicación.
    estado_publicacion: Mapped[str] = mapped_column(
        Enum(*ESTADOS_PUBLICACION, name="estado_publicacion"), default="pendiente"
    )
