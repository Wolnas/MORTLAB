"""Modelo Metodo_Documentos: datasets, avances, informes y enlaces de un proyecto."""
from __future__ import annotations

from datetime import datetime

from sqlalchemy import DateTime, Enum, ForeignKey, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column

from app.database import Base

TIPOS_DOCUMENTO = ("avance", "documento", "imagen", "enlace", "otro")


class MetodoDocumento(Base):
    __tablename__ = "Metodo_Documentos"

    id_documento: Mapped[int] = mapped_column(
        Integer, primary_key=True, autoincrement=True
    )
    id_metodo: Mapped[int] = mapped_column(
        Integer, ForeignKey("Metodo_Cientifico.id_metodo"), nullable=False
    )
    titulo: Mapped[str] = mapped_column(String(300), nullable=False)
    descripcion: Mapped[str | None] = mapped_column(Text, nullable=True)
    tipo: Mapped[str] = mapped_column(Enum(*TIPOS_DOCUMENTO, name="tipo_documento"))
    archivo: Mapped[str | None] = mapped_column(String(300), nullable=True)
    url: Mapped[str | None] = mapped_column(Text, nullable=True)
    fecha_subida: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
