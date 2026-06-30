"""Modelo Investigadores (incluye password_hash agregado por la migración)."""
from __future__ import annotations

from datetime import date
from typing import TYPE_CHECKING

from sqlalchemy import Boolean, Date, Enum, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base

if TYPE_CHECKING:
    from app.models.rama_cientifica import RamaCientifica

ROLES_INVESTIGADOR = ("estudiante", "investigador", "tutor", "PI")


class Investigador(Base):
    __tablename__ = "Investigadores"

    id_investigador: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    nombre: Mapped[str] = mapped_column(String(100), nullable=False)
    apellido: Mapped[str] = mapped_column(String(100), nullable=False)
    email: Mapped[str] = mapped_column(String(150), unique=True, nullable=False)
    # Columna agregada vía sql/alter_password_hash.sql. NULL = sin credenciales aún.
    password_hash: Mapped[str | None] = mapped_column(String(255), nullable=True)
    rol: Mapped[str] = mapped_column(
        Enum(*ROLES_INVESTIGADOR, name="rol_investigador"), nullable=False
    )
    institucion: Mapped[str | None] = mapped_column(String(200), nullable=True)
    fecha_ingreso: Mapped[date | None] = mapped_column(Date, nullable=True)
    activo: Mapped[bool] = mapped_column(Boolean, default=True)  # TINYINT(1)
    # Perfil (columnas agregadas por sql/alter_foro_perfil.sql).
    foto_perfil: Mapped[str | None] = mapped_column(String(300), nullable=True)
    bio: Mapped[str | None] = mapped_column(Text, nullable=True)
    cv_archivo: Mapped[str | None] = mapped_column(String(300), nullable=True)

    # N:M con ramas científicas a través de Investigador_Campo
    ramas: Mapped[list["RamaCientifica"]] = relationship(
        "RamaCientifica",
        secondary="Investigador_Campo",
        back_populates="investigadores",
    )

    @property
    def nombre_completo(self) -> str:
        return f"{self.nombre} {self.apellido}".strip()

    def __repr__(self) -> str:  # pragma: no cover
        return f"<Investigador id={self.id_investigador} email={self.email!r}>"
