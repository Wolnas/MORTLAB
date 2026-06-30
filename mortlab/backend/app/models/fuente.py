"""Modelo Fuentes (bibliografía centralizada por rama científica)."""
from __future__ import annotations

from datetime import datetime

from sqlalchemy import DateTime, Enum, ForeignKey, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column

from app.database import Base

TIPOS_FUENTE = ("libro", "articulo", "sitio_web", "tesis", "revista", "otro")


class Fuente(Base):
    __tablename__ = "Fuentes"

    id_fuente: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    id_rama: Mapped[int] = mapped_column(
        Integer, ForeignKey("Ramas_Cientificas.id_rama"), nullable=False
    )
    id_investigador: Mapped[int | None] = mapped_column(
        Integer, ForeignKey("Investigadores.id_investigador"), nullable=True
    )
    titulo: Mapped[str] = mapped_column(String(300), nullable=False)
    tipo: Mapped[str] = mapped_column(Enum(*TIPOS_FUENTE, name="tipo_fuente"))
    autores: Mapped[str | None] = mapped_column(Text, nullable=True)
    editorial: Mapped[str | None] = mapped_column(String(200), nullable=True)
    anio: Mapped[int | None] = mapped_column(Integer, nullable=True)  # YEAR
    isbn: Mapped[str | None] = mapped_column(String(20), nullable=True)
    url: Mapped[str | None] = mapped_column(Text, nullable=True)
    archivo: Mapped[str | None] = mapped_column(String(300), nullable=True)
    descripcion: Mapped[str | None] = mapped_column(Text, nullable=True)
    fecha_subida: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
