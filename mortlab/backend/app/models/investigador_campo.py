"""Tabla puente Investigador_Campo (N:M entre Investigadores y Ramas_Cientificas)."""
from sqlalchemy import ForeignKey, Integer
from sqlalchemy.orm import Mapped, mapped_column

from app.database import Base


class InvestigadorCampo(Base):
    __tablename__ = "Investigador_Campo"

    id_investigador: Mapped[int] = mapped_column(
        Integer,
        ForeignKey("Investigadores.id_investigador", ondelete="CASCADE"),
        primary_key=True,
    )
    id_rama: Mapped[int] = mapped_column(
        Integer,
        ForeignKey("Ramas_Cientificas.id_rama", ondelete="CASCADE"),
        primary_key=True,
    )
