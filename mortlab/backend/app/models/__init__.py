"""Modelos SQLAlchemy de MORTLAB (uno por tabla).

Importarlos aquí asegura que las relaciones se resuelvan al cargar el paquete.
Las tablas YA existen en BASE_DATOS_1: estos modelos solo mapean el esquema.
"""
from app.models.rama_cientifica import RamaCientifica
from app.models.investigador import Investigador
from app.models.investigador_campo import InvestigadorCampo
from app.models.paper import Paper
from app.models.evento import Evento, EventoParticipacion
from app.models.metodo_cientifico import MetodoCientifico, ProyectoEquipo
from app.models.metodo_documento import MetodoDocumento
from app.models.proyecto_invitacion import ProyectoInvitacion
from app.models.review import Review
from app.models.review_voto import ReviewVoto
from app.models.fuente import Fuente

__all__ = [
    "RamaCientifica",
    "Investigador",
    "InvestigadorCampo",
    "Paper",
    "Evento",
    "EventoParticipacion",
    "MetodoCientifico",
    "ProyectoEquipo",
    "MetodoDocumento",
    "ProyectoInvitacion",
    "Review",
    "ReviewVoto",
    "Fuente",
]
