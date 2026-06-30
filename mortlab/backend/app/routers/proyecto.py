"""Espacio de trabajo de un proyecto: detalle, equipo, invitaciones y documentos.

Reutiliza helpers del router de campo (_verificar_campo, _equipo_de). El espacio
de trabajo (documentos/datasets/avances) es privado del equipo del proyecto.
"""
from datetime import datetime

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.auth.dependencies import get_current_investigador
from app.database import get_db
from app.models.investigador import Investigador
from app.models.investigador_campo import InvestigadorCampo
from app.models.metodo_cientifico import (
    ESTADOS_METODO,
    FASES_METODO,
    MetodoCientifico,
    ProyectoEquipo,
)
from app.models.metodo_documento import TIPOS_DOCUMENTO, MetodoDocumento
from app.models.proyecto_invitacion import ProyectoInvitacion
from app.routers.campo import ROLES_REVISORES, _equipo_de
from app.schemas.proyecto import (
    CandidatoOut,
    DocumentoCreate,
    DocumentoOut,
    InvitacionOut,
    ProyectoDetailOut,
    ProyectoUpdate,
)
from app.schemas.campo import InvitarRequest

router = APIRouter(tags=["proyecto"])


def _get_proyecto(db: Session, id_metodo: int) -> MetodoCientifico:
    proyecto = db.get(MetodoCientifico, id_metodo)
    if proyecto is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="El proyecto no existe."
        )
    return proyecto


def _rol_en_equipo(db: Session, id_metodo: int, id_investigador: int) -> str | None:
    """Rol del investigador en el equipo ('lider'/'miembro') o None si no pertenece."""
    fila = db.get(
        ProyectoEquipo, {"id_metodo": id_metodo, "id_investigador": id_investigador}
    )
    return fila.rol_en_equipo if fila is not None else None


def _exigir_equipo(db: Session, proyecto: MetodoCientifico, current: Investigador) -> str:
    """Exige que el usuario sea del equipo (o tutor/PI). Devuelve su rol en equipo."""
    rol = _rol_en_equipo(db, proyecto.id_metodo, current.id_investigador)
    if rol is None and current.rol not in ROLES_REVISORES:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Solo el equipo del proyecto puede acceder a su espacio.",
        )
    return rol or ""


def _detalle(db: Session, proyecto: MetodoCientifico, current: Investigador) -> ProyectoDetailOut:
    rol = _rol_en_equipo(db, proyecto.id_metodo, current.id_investigador)
    return ProyectoDetailOut(
        id_metodo=proyecto.id_metodo,
        id_rama=proyecto.id_rama,
        titulo=proyecto.titulo,
        descripcion=proyecto.descripcion,
        fase_actual=proyecto.fase_actual,
        estado=proyecto.estado,
        fecha_inicio=proyecto.fecha_inicio,
        fecha_actualizacion=proyecto.fecha_actualizacion,
        equipo=_equipo_de(db, proyecto.id_metodo),
        soy_lider=rol == "lider",
    )


# ---------------------------------------------------------------------------
# Detalle y actualización del proyecto
# ---------------------------------------------------------------------------

@router.get("/proyecto/{id_metodo}", response_model=ProyectoDetailOut)
def detalle_proyecto(
    id_metodo: int,
    current: Investigador = Depends(get_current_investigador),
    db: Session = Depends(get_db),
) -> ProyectoDetailOut:
    """Detalle del proyecto (equipo + fase). Accesible al equipo y a tutor/PI."""
    proyecto = _get_proyecto(db, id_metodo)
    _exigir_equipo(db, proyecto, current)
    return _detalle(db, proyecto, current)


@router.patch("/proyecto/{id_metodo}", response_model=ProyectoDetailOut)
def actualizar_proyecto(
    id_metodo: int,
    payload: ProyectoUpdate,
    current: Investigador = Depends(get_current_investigador),
    db: Session = Depends(get_db),
) -> ProyectoDetailOut:
    """Actualiza fase/estado del proyecto cuando hay avances (solo el líder)."""
    proyecto = _get_proyecto(db, id_metodo)
    if _rol_en_equipo(db, id_metodo, current.id_investigador) != "lider":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Solo el líder del proyecto puede actualizarlo.",
        )

    if payload.fase_actual is not None:
        if payload.fase_actual not in FASES_METODO:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Fase inválida. Usa una de: {', '.join(FASES_METODO)}.",
            )
        proyecto.fase_actual = payload.fase_actual
    if payload.estado is not None:
        if payload.estado not in ESTADOS_METODO:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Estado inválido. Usa uno de: {', '.join(ESTADOS_METODO)}.",
            )
        proyecto.estado = payload.estado

    proyecto.fecha_actualizacion = datetime.now()
    db.commit()
    db.refresh(proyecto)
    return _detalle(db, proyecto, current)


# ---------------------------------------------------------------------------
# Invitaciones (campana)
# ---------------------------------------------------------------------------

@router.get("/proyecto/{id_metodo}/candidatos", response_model=list[CandidatoOut])
def candidatos_proyecto(
    id_metodo: int,
    current: Investigador = Depends(get_current_investigador),
    db: Session = Depends(get_db),
) -> list[CandidatoOut]:
    """Investigadores del campo del proyecto que aún no están en el equipo ni invitados."""
    proyecto = _get_proyecto(db, id_metodo)
    _exigir_equipo(db, proyecto, current)

    ya_en_equipo = select(ProyectoEquipo.id_investigador).where(
        ProyectoEquipo.id_metodo == id_metodo
    )
    ya_invitados = select(ProyectoInvitacion.id_investigador).where(
        ProyectoInvitacion.id_metodo == id_metodo,
        ProyectoInvitacion.estado == "pendiente",
    )
    investigadores = db.scalars(
        select(Investigador)
        .join(InvestigadorCampo, InvestigadorCampo.id_investigador == Investigador.id_investigador)
        .where(InvestigadorCampo.id_rama == proyecto.id_rama)
        .where(Investigador.activo.is_(True))
        .where(Investigador.id_investigador.not_in(ya_en_equipo))
        .where(Investigador.id_investigador.not_in(ya_invitados))
        .order_by(Investigador.apellido, Investigador.nombre)
    )
    return [
        CandidatoOut(
            id_investigador=i.id_investigador,
            nombre_completo=i.nombre_completo,
            rol=i.rol,
        )
        for i in investigadores
    ]


@router.post(
    "/proyecto/{id_metodo}/invitar",
    status_code=status.HTTP_201_CREATED,
    response_model=InvitacionOut,
)
def invitar_miembro(
    id_metodo: int,
    payload: InvitarRequest,
    current: Investigador = Depends(get_current_investigador),
    db: Session = Depends(get_db),
) -> InvitacionOut:
    """Envía una invitación para unirse al equipo (el invitado la acepta/rechaza)."""
    proyecto = _get_proyecto(db, id_metodo)
    # Solo un integrante del equipo puede invitar.
    if _rol_en_equipo(db, id_metodo, current.id_investigador) is None:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Solo los miembros del equipo pueden invitar.",
        )

    invitado = db.get(Investigador, payload.id_investigador)
    if invitado is None or not invitado.activo:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="El investigador a invitar no existe.",
        )
    # Debe pertenecer al grupo de investigación (campo) del proyecto.
    if db.get(
        InvestigadorCampo,
        {"id_investigador": invitado.id_investigador, "id_rama": proyecto.id_rama},
    ) is None:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Ese investigador no pertenece al grupo de este campo.",
        )
    # No invitar a quien ya está en el equipo.
    if _rol_en_equipo(db, id_metodo, invitado.id_investigador) is not None:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Ese investigador ya forma parte del equipo.",
        )
    # No duplicar invitaciones pendientes.
    pendiente = db.scalar(
        select(ProyectoInvitacion).where(
            ProyectoInvitacion.id_metodo == id_metodo,
            ProyectoInvitacion.id_investigador == invitado.id_investigador,
            ProyectoInvitacion.estado == "pendiente",
        )
    )
    if pendiente is not None:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Ya hay una invitación pendiente para ese investigador.",
        )

    invitacion = ProyectoInvitacion(
        id_metodo=id_metodo,
        id_investigador=invitado.id_investigador,
        id_invitador=current.id_investigador,
        estado="pendiente",
        fecha=datetime.now(),
    )
    db.add(invitacion)
    db.commit()
    db.refresh(invitacion)
    return InvitacionOut(
        id_invitacion=invitacion.id_invitacion,
        id_metodo=id_metodo,
        titulo_proyecto=proyecto.titulo,
        invitador=current.nombre_completo,
        fecha=invitacion.fecha,
    )


@router.get("/invitaciones", response_model=list[InvitacionOut])
def mis_invitaciones(
    current: Investigador = Depends(get_current_investigador),
    db: Session = Depends(get_db),
) -> list[InvitacionOut]:
    """Invitaciones pendientes del investigador autenticado (campana)."""
    filas = db.execute(
        select(ProyectoInvitacion, MetodoCientifico.titulo, Investigador)
        .join(MetodoCientifico, MetodoCientifico.id_metodo == ProyectoInvitacion.id_metodo)
        .join(Investigador, Investigador.id_investigador == ProyectoInvitacion.id_invitador)
        .where(ProyectoInvitacion.id_investigador == current.id_investigador)
        .where(ProyectoInvitacion.estado == "pendiente")
        .order_by(ProyectoInvitacion.fecha.desc())
    ).all()
    return [
        InvitacionOut(
            id_invitacion=inv.id_invitacion,
            id_metodo=inv.id_metodo,
            titulo_proyecto=titulo,
            invitador=invitador.nombre_completo,
            fecha=inv.fecha,
        )
        for (inv, titulo, invitador) in filas
    ]


def _resolver_invitacion(
    db: Session, id_invitacion: int, current: Investigador
) -> ProyectoInvitacion:
    """Carga una invitación pendiente verificando que sea del usuario actual."""
    invitacion = db.get(ProyectoInvitacion, id_invitacion)
    if invitacion is None or invitacion.id_investigador != current.id_investigador:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Invitación no encontrada."
        )
    if invitacion.estado != "pendiente":
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Esta invitación ya fue respondida.",
        )
    return invitacion


@router.post("/invitaciones/{id_invitacion}/aceptar", status_code=status.HTTP_200_OK)
def aceptar_invitacion(
    id_invitacion: int,
    current: Investigador = Depends(get_current_investigador),
    db: Session = Depends(get_db),
) -> dict:
    """Acepta la invitación: entra al equipo como 'miembro'."""
    invitacion = _resolver_invitacion(db, id_invitacion, current)

    # Idempotente frente a una membresía previa.
    if _rol_en_equipo(db, invitacion.id_metodo, current.id_investigador) is None:
        db.add(
            ProyectoEquipo(
                id_metodo=invitacion.id_metodo,
                id_investigador=current.id_investigador,
                rol_en_equipo="miembro",
                fecha_union=datetime.now(),
            )
        )
    invitacion.estado = "aceptada"
    db.commit()
    return {"ok": True, "id_metodo": invitacion.id_metodo}


@router.post("/invitaciones/{id_invitacion}/rechazar", status_code=status.HTTP_200_OK)
def rechazar_invitacion(
    id_invitacion: int,
    current: Investigador = Depends(get_current_investigador),
    db: Session = Depends(get_db),
) -> dict:
    """Rechaza la invitación."""
    invitacion = _resolver_invitacion(db, id_invitacion, current)
    invitacion.estado = "rechazada"
    db.commit()
    return {"ok": True}


# ---------------------------------------------------------------------------
# Documentos / datasets / avances (espacio de trabajo del equipo)
# ---------------------------------------------------------------------------

@router.get("/proyecto/{id_metodo}/documentos", response_model=list[DocumentoOut])
def listar_documentos(
    id_metodo: int,
    current: Investigador = Depends(get_current_investigador),
    db: Session = Depends(get_db),
) -> list[MetodoDocumento]:
    """Documentos del proyecto (datasets, avances, informes). Solo el equipo."""
    proyecto = _get_proyecto(db, id_metodo)
    _exigir_equipo(db, proyecto, current)
    return list(
        db.scalars(
            select(MetodoDocumento)
            .where(MetodoDocumento.id_metodo == id_metodo)
            .order_by(MetodoDocumento.fecha_subida.desc())
        )
    )


@router.post(
    "/proyecto/{id_metodo}/documentos",
    response_model=DocumentoOut,
    status_code=status.HTTP_201_CREATED,
)
def crear_documento(
    id_metodo: int,
    payload: DocumentoCreate,
    current: Investigador = Depends(get_current_investigador),
    db: Session = Depends(get_db),
) -> MetodoDocumento:
    """Registra un documento del proyecto (archivo subido o enlace). Solo el equipo."""
    proyecto = _get_proyecto(db, id_metodo)
    _exigir_equipo(db, proyecto, current)

    if payload.tipo not in TIPOS_DOCUMENTO:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Tipo inválido. Usa uno de: {', '.join(TIPOS_DOCUMENTO)}.",
        )
    if not payload.archivo and not payload.url:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Adjunta un archivo o un enlace.",
        )

    documento = MetodoDocumento(
        id_metodo=id_metodo,
        titulo=payload.titulo,
        descripcion=payload.descripcion,
        tipo=payload.tipo,
        archivo=payload.archivo,
        url=payload.url,
        fecha_subida=datetime.now(),
    )
    db.add(documento)
    # Subir un avance actualiza la fecha de actividad del proyecto.
    proyecto.fecha_actualizacion = datetime.now()
    db.commit()
    db.refresh(documento)
    return documento
