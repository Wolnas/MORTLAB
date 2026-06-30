"""Modelo Ramas_Cientificas (jerarquía científica con auto-referencia)."""
from __future__ import annotations

from typing import TYPE_CHECKING

from sqlalchemy import Boolean, ForeignKey, Integer, SmallInteger, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base

if TYPE_CHECKING:
    from app.models.investigador import Investigador


class RamaCientifica(Base):
    __tablename__ = "Ramas_Cientificas"

    id_rama: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    nombre: Mapped[str] = mapped_column(String(100), nullable=False)
    descripcion: Mapped[str | None] = mapped_column(Text, nullable=True)
    id_rama_padre: Mapped[int | None] = mapped_column(
        Integer, ForeignKey("Ramas_Cientificas.id_rama"), nullable=True
    )
    nivel: Mapped[int | None] = mapped_column(SmallInteger, nullable=True)  # TINYINT
    activo: Mapped[bool] = mapped_column(Boolean, default=True)  # TINYINT(1)

    # Auto-referencia: árbol de ramas (padre / hijas)
    padre: Mapped["RamaCientifica | None"] = relationship(
        "RamaCientifica",
        remote_side=[id_rama],
        back_populates="hijas",
    )
    hijas: Mapped[list["RamaCientifica"]] = relationship(
        "RamaCientifica",
        back_populates="padre",
        cascade="all",
    )

    # N:M con investigadores a través de Investigador_Campo
    investigadores: Mapped[list["Investigador"]] = relationship(
        "Investigador",
        secondary="Investigador_Campo",
        back_populates="ramas",
    )

    def __repr__(self) -> str:  # pragma: no cover
        return f"<RamaCientifica id={self.id_rama} nombre={self.nombre!r}>"
