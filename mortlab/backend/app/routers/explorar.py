"""Vista global: papers y eventos de TODOS los campos (pantalla de exploración).

A diferencia de /campo/..., aquí no se filtra ni se exige campo asignado: cualquier
investigador autenticado ve los papers publicados y los eventos de todo el laboratorio.
"""
from fastapi import APIRouter, Depends
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.auth.dependencies import get_current_investigador
from app.database import get_db
from app.models.evento import Evento
from app.models.investigador import Investigador
from app.models.paper import Paper
from app.schemas.campo import EventoOut
from app.schemas.paper import PaperOut

router = APIRouter(prefix="/global", tags=["global"])


@router.get("/papers", response_model=list[PaperOut])
def papers_global(
    _: Investigador = Depends(get_current_investigador),
    db: Session = Depends(get_db),
) -> list[Paper]:
    """Todos los papers publicados, de cualquier campo, más recientes primero."""
    return list(
        db.scalars(
            select(Paper)
            .where(Paper.estado_publicacion == "publicado")
            .order_by(Paper.fecha_publicacion.desc())
        )
    )


@router.get("/eventos", response_model=list[EventoOut])
def eventos_global(
    _: Investigador = Depends(get_current_investigador),
    db: Session = Depends(get_db),
) -> list[Evento]:
    """Todos los eventos del laboratorio, más próximos/recientes primero."""
    return list(
        db.scalars(select(Evento).order_by(Evento.fecha_inicio.desc()))
    )
