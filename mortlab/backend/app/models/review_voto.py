"""Modelo Review_Votos: voto (+1/-1) de un investigador sobre una review."""
from sqlalchemy import ForeignKey, Integer, SmallInteger
from sqlalchemy.orm import Mapped, mapped_column

from app.database import Base


class ReviewVoto(Base):
    __tablename__ = "Review_Votos"

    id_review: Mapped[int] = mapped_column(
        Integer, ForeignKey("Reviews.id_review"), primary_key=True
    )
    id_investigador: Mapped[int] = mapped_column(
        Integer, ForeignKey("Investigadores.id_investigador"), primary_key=True
    )
    valor: Mapped[int] = mapped_column(SmallInteger, nullable=False)  # 1 | -1
