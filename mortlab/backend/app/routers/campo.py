"""Dashboard de un campo científico: resumen, proyectos, eventos, foro y opiniones.

Las rutas usan prefijos mixtos (/campos, /campo, /proyecto) según el recurso,
por eso el router no declara un prefix único.
"""
from datetime import date, datetime

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import func, or_, select
from sqlalchemy.orm import Session

from app.auth.dependencies import get_current_investigador
from app.database import get_db
from app.models.evento import TIPOS_EVENTO, Evento, EventoParticipacion
from app.models.fuente import TIPOS_FUENTE, Fuente
from app.models.investigador import Investigador
from app.models.investigador_campo import InvestigadorCampo
from app.models.metodo_cientifico import MetodoCientifico, ProyectoEquipo
from app.models.paper import ESTADOS_PUBLICACION, Paper
from app.models.rama_cientifica import RamaCientifica
from app.models.review import ESTADOS_REVIEW, Review
from app.models.review_voto import ReviewVoto
from app.schemas.campo import (
    EventoCreate,
    EventoOut,
    ForoProyectoOut,
    MiembroEquipoOut,
    OpinarRequest,
    OpinionOut,
    ProyectoCreate,
    ProyectoOut,
    ResumenCampoOut,
    VotoRequest,
)
from app.schemas.paper import (
    PaperCreate,
    PaperDetailOut,
    PaperOut,
    PaperReviewOut,
    RevisarPaperRequest,
)
from app.schemas.fuente import FuenteCreate, FuenteOut

router = APIRouter(tags=["campo"])

# Roles que pueden dictaminar un estado distinto de 'pendiente' en una Review.
ROLES_REVISORES = ("PI", "tutor")


def _verificar_campo(db: Session, id_investigador: int, id_rama: int) -> RamaCientifica:
    """Confirma que el investigador tenga ese campo asignado; si no, 403.

    Devuelve la rama (para reutilizar su nombre en las respuestas).
    """
    rama = db.get(RamaCientifica, id_rama)
    if rama is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="El campo no existe."
        )
    asignado = db.get(
        InvestigadorCampo,
        {"id_investigador": id_investigador, "id_rama": id_rama},
    )
    if asignado is None:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="No tienes este campo científico asignado.",
        )
    return rama


def _equipo_de(db: Session, id_metodo: int) -> list[MiembroEquipoOut]:
    """Integrantes del equipo de un proyecto (Proyecto_Equipo + Investigadores)."""
    filas = db.execute(
        select(ProyectoEquipo.id_investigador, ProyectoEquipo.rol_en_equipo, Investigador)
        .join(Investigador, Investigador.id_investigador == ProyectoEquipo.id_investigador)
        .where(ProyectoEquipo.id_metodo == id_metodo)
        .order_by(ProyectoEquipo.rol_en_equipo)  # 'lider' antes que 'miembro'
    ).all()
    return [
        MiembroEquipoOut(
            id_investigador=inv.id_investigador,
            nombre_completo=inv.nombre_completo,
            rol_en_equipo=rol,
        )
        for (_id, rol, inv) in filas
    ]


# ---------------------------------------------------------------------------
# Resumen del dashboard
# ---------------------------------------------------------------------------

@router.get("/campos/{id_rama}/resumen", response_model=ResumenCampoOut)
def resumen_campo(
    id_rama: int,
    current: Investigador = Depends(get_current_investigador),
    db: Session = Depends(get_db),
) -> ResumenCampoOut:
    """Conteos de las 5 secciones del dashboard para el campo indicado."""
    rama = _verificar_campo(db, current.id_investigador, id_rama)
    yo = current.id_investigador

    total_papers = db.scalar(
        select(func.count()).select_from(Paper).where(Paper.id_rama == id_rama)
    )

    total_eventos = db.scalar(
        select(func.count(func.distinct(EventoParticipacion.id_evento)))
        .join(
            InvestigadorCampo,
            InvestigadorCampo.id_investigador == EventoParticipacion.id_investigador,
        )
        .where(InvestigadorCampo.id_rama == id_rama)
    )

    mis_proyectos = db.scalar(
        select(func.count())
        .select_from(MetodoCientifico)
        .join(ProyectoEquipo, ProyectoEquipo.id_metodo == MetodoCientifico.id_metodo)
        .where(MetodoCientifico.id_rama == id_rama)
        .where(ProyectoEquipo.id_investigador == yo)
    )

    es_miembro = (
        select(ProyectoEquipo.id_metodo)
        .where(ProyectoEquipo.id_metodo == MetodoCientifico.id_metodo)
        .where(ProyectoEquipo.id_investigador == yo)
    )
    proyectos_foro = db.scalar(
        select(func.count())
        .select_from(MetodoCientifico)
        .where(MetodoCientifico.id_rama == id_rama)
        .where(~es_miembro.exists())
    )

    total_fuentes = db.scalar(
        select(func.count()).select_from(Fuente).where(Fuente.id_rama == id_rama)
    )

    return ResumenCampoOut(
        id_rama=id_rama,
        nombre_campo=rama.nombre,
        total_papers=total_papers or 0,
        total_eventos=total_eventos or 0,
        mis_proyectos=mis_proyectos or 0,
        proyectos_foro=proyectos_foro or 0,
        total_fuentes=total_fuentes or 0,
    )


# ---------------------------------------------------------------------------
# Mis proyectos
# ---------------------------------------------------------------------------

@router.get("/campo/{id_rama}/mis-proyectos", response_model=list[ProyectoOut])
def mis_proyectos(
    id_rama: int,
    current: Investigador = Depends(get_current_investigador),
    db: Session = Depends(get_db),
) -> list[ProyectoOut]:
    """Proyectos del campo donde el investigador autenticado forma parte del equipo."""
    _verificar_campo(db, current.id_investigador, id_rama)
    proyectos = list(
        db.scalars(
            select(MetodoCientifico)
            .join(ProyectoEquipo, ProyectoEquipo.id_metodo == MetodoCientifico.id_metodo)
            .where(MetodoCientifico.id_rama == id_rama)
            .where(ProyectoEquipo.id_investigador == current.id_investigador)
            .order_by(MetodoCientifico.fecha_actualizacion.desc())
        )
    )
    return [
        ProyectoOut(
            id_metodo=p.id_metodo,
            titulo=p.titulo,
            descripcion=p.descripcion,
            fase_actual=p.fase_actual,
            estado=p.estado,
            fecha_inicio=p.fecha_inicio,
            fecha_actualizacion=p.fecha_actualizacion,
            equipo=_equipo_de(db, p.id_metodo),
        )
        for p in proyectos
    ]


@router.post(
    "/campo/{id_rama}/proyecto",
    response_model=ProyectoOut,
    status_code=status.HTTP_201_CREATED,
)
def crear_proyecto(
    id_rama: int,
    payload: ProyectoCreate,
    current: Investigador = Depends(get_current_investigador),
    db: Session = Depends(get_db),
) -> ProyectoOut:
    """Crea un Metodo_Cientifico; el creador entra al equipo como 'lider'."""
    _verificar_campo(db, current.id_investigador, id_rama)
    ahora = datetime.now()

    proyecto = MetodoCientifico(
        id_rama=id_rama,
        id_investigador=current.id_investigador,
        titulo=payload.titulo,
        descripcion=payload.descripcion,
        fase_actual="observacion",
        estado="en_curso",
        fecha_inicio=ahora.date(),
        fecha_actualizacion=ahora,
    )
    db.add(proyecto)
    db.flush()  # asigna id_metodo sin cerrar la transacción

    db.add(
        ProyectoEquipo(
            id_metodo=proyecto.id_metodo,
            id_investigador=current.id_investigador,
            rol_en_equipo="lider",
            fecha_union=ahora,
        )
    )
    db.commit()
    db.refresh(proyecto)

    return ProyectoOut(
        id_metodo=proyecto.id_metodo,
        titulo=proyecto.titulo,
        descripcion=proyecto.descripcion,
        fase_actual=proyecto.fase_actual,
        estado=proyecto.estado,
        fecha_inicio=proyecto.fecha_inicio,
        fecha_actualizacion=proyecto.fecha_actualizacion,
        equipo=_equipo_de(db, proyecto.id_metodo),
    )


# La invitación de miembros vive ahora en routers/proyecto.py (sistema de
# invitaciones con campana: invitar / aceptar / rechazar).


# ---------------------------------------------------------------------------
# Eventos del campo
# ---------------------------------------------------------------------------

@router.get("/campo/{id_rama}/eventos", response_model=list[EventoOut])
def eventos_campo(
    id_rama: int,
    current: Investigador = Depends(get_current_investigador),
    db: Session = Depends(get_db),
) -> list[Evento]:
    """Eventos en los que participan investigadores de este campo."""
    _verificar_campo(db, current.id_investigador, id_rama)
    return list(
        db.scalars(
            select(Evento)
            .distinct()
            .join(EventoParticipacion, EventoParticipacion.id_evento == Evento.id_evento)
            .join(
                InvestigadorCampo,
                InvestigadorCampo.id_investigador == EventoParticipacion.id_investigador,
            )
            .where(InvestigadorCampo.id_rama == id_rama)
            .order_by(Evento.fecha_inicio.desc())
        )
    )


@router.post(
    "/campo/{id_rama}/eventos",
    response_model=EventoOut,
    status_code=status.HTTP_201_CREATED,
)
def crear_evento(
    id_rama: int,
    payload: EventoCreate,
    current: Investigador = Depends(get_current_investigador),
    db: Session = Depends(get_db),
) -> Evento:
    """Crea un evento (solo tutor/PI). El creador se registra como organizador.

    Eventos no tiene id_rama: la participación del creador (que tiene este campo
    asignado) es lo que vincula el evento al campo en el listado.
    """
    _verificar_campo(db, current.id_investigador, id_rama)
    if current.rol not in ROLES_REVISORES:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Solo un tutor o PI puede crear eventos.",
        )
    if payload.tipo not in TIPOS_EVENTO:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Tipo inválido. Usa uno de: {', '.join(TIPOS_EVENTO)}.",
        )

    evento = Evento(
        nombre=payload.nombre,
        tipo=payload.tipo,
        lugar=payload.lugar,
        fecha_inicio=payload.fecha_inicio,
        fecha_fin=payload.fecha_fin,
        url=payload.url,
        foto=payload.foto,
        descripcion=payload.descripcion,
    )
    db.add(evento)
    db.flush()  # asigna id_evento sin cerrar la transacción

    # Vincula el evento al campo: el creador participa como organizador.
    db.add(
        EventoParticipacion(
            id_evento=evento.id_evento,
            id_investigador=current.id_investigador,
            id_paper=None,
            rol_en_evento="organizador",
        )
    )
    db.commit()
    db.refresh(evento)
    return evento


# ---------------------------------------------------------------------------
# Foro de semilleros (proyectos de otros equipos)
# ---------------------------------------------------------------------------

@router.get("/campo/{id_rama}/foro", response_model=list[ForoProyectoOut])
def foro_campo(
    id_rama: int,
    current: Investigador = Depends(get_current_investigador),
    db: Session = Depends(get_db),
) -> list[ForoProyectoOut]:
    """Proyectos del campo de OTROS equipos (excluye los del investigador)."""
    _verificar_campo(db, current.id_investigador, id_rama)
    yo = current.id_investigador

    es_miembro = (
        select(ProyectoEquipo.id_metodo)
        .where(ProyectoEquipo.id_metodo == MetodoCientifico.id_metodo)
        .where(ProyectoEquipo.id_investigador == yo)
    )
    proyectos = list(
        db.scalars(
            select(MetodoCientifico)
            .where(MetodoCientifico.id_rama == id_rama)
            .where(~es_miembro.exists())
            .order_by(MetodoCientifico.fecha_actualizacion.desc())
        )
    )
    return [
        ForoProyectoOut(
            id_metodo=p.id_metodo,
            titulo=p.titulo,
            fase_actual=p.fase_actual,
            estado=p.estado,
            equipo=[m.nombre_completo for m in _equipo_de(db, p.id_metodo)],
        )
        for p in proyectos
    ]


# ---------------------------------------------------------------------------
# Opiniones sobre un proyecto (Reviews con id_metodo)
# ---------------------------------------------------------------------------

@router.get("/proyecto/{id_metodo}/opiniones", response_model=list[OpinionOut])
def opiniones_proyecto(
    id_metodo: int,
    current: Investigador = Depends(get_current_investigador),
    db: Session = Depends(get_db),
) -> list[OpinionOut]:
    """Comentarios del foro sobre el proyecto, con su hilo y conteo de votos."""
    if db.get(MetodoCientifico, id_metodo) is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="El proyecto no existe."
        )
    filas = db.execute(
        select(Review, Investigador)
        .join(Investigador, Investigador.id_investigador == Review.id_investigador)
        .where(Review.id_metodo == id_metodo)
        .order_by(Review.fecha.asc())
    ).all()

    ids = [rev.id_review for (rev, _inv) in filas]
    # Suma de votos por review.
    votos_por_review: dict[int, int] = {}
    mis_votos: dict[int, int] = {}
    if ids:
        for rid, suma in db.execute(
            select(ReviewVoto.id_review, func.coalesce(func.sum(ReviewVoto.valor), 0))
            .where(ReviewVoto.id_review.in_(ids))
            .group_by(ReviewVoto.id_review)
        ).all():
            votos_por_review[rid] = int(suma)
        for rid, valor in db.execute(
            select(ReviewVoto.id_review, ReviewVoto.valor)
            .where(ReviewVoto.id_review.in_(ids))
            .where(ReviewVoto.id_investigador == current.id_investigador)
        ).all():
            mis_votos[rid] = valor

    return [
        OpinionOut(
            id_review=rev.id_review,
            id_investigador=rev.id_investigador,
            autor=inv.nombre_completo,
            autor_foto=inv.foto_perfil,
            id_review_padre=rev.id_review_padre,
            comentario=rev.comentario,
            estado=rev.estado,
            fecha=rev.fecha,
            votos=votos_por_review.get(rev.id_review, 0),
            mi_voto=mis_votos.get(rev.id_review, 0),
        )
        for (rev, inv) in filas
    ]


@router.post(
    "/proyecto/{id_metodo}/opinar",
    response_model=OpinionOut,
    status_code=status.HTTP_201_CREATED,
)
def opinar_proyecto(
    id_metodo: int,
    payload: OpinarRequest,
    current: Investigador = Depends(get_current_investigador),
    db: Session = Depends(get_db),
) -> OpinionOut:
    """Crea un comentario del foro (id_paper NULL). id_review_padre => respuesta.

    Solo PI/tutor pueden fijar un estado distinto de 'pendiente' (dictamen).
    """
    if db.get(MetodoCientifico, id_metodo) is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="El proyecto no existe."
        )

    estado = payload.estado or "pendiente"
    if estado not in ESTADOS_REVIEW:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Estado inválido. Usa uno de: {', '.join(ESTADOS_REVIEW)}.",
        )
    if estado != "pendiente" and current.rol not in ROLES_REVISORES:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Solo PI o tutor pueden dictaminar un estado. Tu opinión queda como 'pendiente'.",
        )

    # Si es respuesta, el padre debe existir y pertenecer al mismo proyecto.
    if payload.id_review_padre is not None:
        padre = db.get(Review, payload.id_review_padre)
        if padre is None or padre.id_metodo != id_metodo:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="El comentario al que respondes no existe en este proyecto.",
            )

    review = Review(
        id_paper=None,
        id_metodo=id_metodo,
        id_investigador=current.id_investigador,
        id_review_padre=payload.id_review_padre,
        comentario=payload.comentario,
        estado=estado,
        fecha=datetime.now(),
    )
    db.add(review)
    db.commit()
    db.refresh(review)

    return OpinionOut(
        id_review=review.id_review,
        id_investigador=review.id_investigador,
        autor=current.nombre_completo,
        autor_foto=current.foto_perfil,
        id_review_padre=review.id_review_padre,
        comentario=review.comentario,
        estado=review.estado,
        fecha=review.fecha,
        votos=0,
        mi_voto=0,
    )


@router.post("/review/{id_review}/voto", status_code=status.HTTP_200_OK)
def votar_review(
    id_review: int,
    payload: VotoRequest,
    current: Investigador = Depends(get_current_investigador),
    db: Session = Depends(get_db),
) -> dict:
    """Vota una review: valor 1 / -1, o 0 para quitar el voto. Un voto por persona."""
    if payload.valor not in (-1, 0, 1):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="El voto debe ser 1, -1 o 0.",
        )
    if db.get(Review, id_review) is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="El comentario no existe."
        )

    voto = db.get(
        ReviewVoto,
        {"id_review": id_review, "id_investigador": current.id_investigador},
    )
    if payload.valor == 0:
        if voto is not None:
            db.delete(voto)
    elif voto is None:
        db.add(
            ReviewVoto(
                id_review=id_review,
                id_investigador=current.id_investigador,
                valor=payload.valor,
            )
        )
    else:
        voto.valor = payload.valor
    db.commit()

    total = db.scalar(
        select(func.coalesce(func.sum(ReviewVoto.valor), 0)).where(
            ReviewVoto.id_review == id_review
        )
    )
    return {"id_review": id_review, "votos": int(total or 0), "mi_voto": payload.valor}


# ---------------------------------------------------------------------------
# Papers: subida, listado con filtros, detalle y revisión
# ---------------------------------------------------------------------------

# Dictámenes válidos al revisar un paper (no se admite 'pendiente').
VEREDICTOS_PAPER = ("aprobado", "con_observaciones", "rechazado")


def _puede_ver_reviews(current: Investigador, paper: Paper) -> bool:
    """El autor del paper o cualquier tutor/PI pueden ver sus reviews."""
    return (
        current.rol in ROLES_REVISORES
        or paper.id_investigador == current.id_investigador
    )


@router.post(
    "/campo/{id_rama}/papers",
    response_model=PaperOut,
    status_code=status.HTTP_201_CREATED,
)
def crear_paper(
    id_rama: int,
    payload: PaperCreate,
    current: Investigador = Depends(get_current_investigador),
    db: Session = Depends(get_db),
) -> Paper:
    """Sube un paper. tutor/PI publican directo; el resto queda 'pendiente'."""
    _verificar_campo(db, current.id_investigador, id_rama)

    estado = "publicado" if current.rol in ROLES_REVISORES else "pendiente"
    paper = Paper(
        id_rama=id_rama,
        id_investigador=current.id_investigador,
        titulo=payload.titulo,
        resumen=payload.resumen,
        autores=payload.autores,
        doi=payload.doi,
        url=payload.url,
        archivo=payload.archivo,
        fecha_publicacion=payload.fecha_publicacion,
        fecha_subida=datetime.now(),
        estado_publicacion=estado,
    )
    db.add(paper)
    db.commit()
    db.refresh(paper)
    return paper


@router.get("/campo/{id_rama}/papers", response_model=list[PaperOut])
def listar_papers(
    id_rama: int,
    desde: date | None = Query(default=None),
    hasta: date | None = Query(default=None),
    estado: str | None = Query(default=None),
    busqueda: str | None = Query(default=None),
    orden: str = Query(default="mas_reciente"),
    current: Investigador = Depends(get_current_investigador),
    db: Session = Depends(get_db),
) -> list[Paper]:
    """Lista papers del campo con filtros. La visibilidad depende del rol.

    - tutor/PI: ven todo el campo y pueden filtrar por cualquier estado.
    - estudiante/investigador: ven 'publicado' + los suyos (en cualquier estado).
    """
    _verificar_campo(db, current.id_investigador, id_rama)
    es_revisor = current.rol in ROLES_REVISORES
    mios = Paper.id_investigador == current.id_investigador

    q = select(Paper).where(Paper.id_rama == id_rama)

    if desde is not None:
        q = q.where(Paper.fecha_publicacion >= desde)
    if hasta is not None:
        q = q.where(Paper.fecha_publicacion <= hasta)
    if busqueda:
        patron = f"%{busqueda}%"
        q = q.where(or_(Paper.titulo.ilike(patron), Paper.autores.ilike(patron)))

    if estado is not None:
        if estado not in ESTADOS_PUBLICACION:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Estado inválido. Usa uno de: {', '.join(ESTADOS_PUBLICACION)}.",
            )
        if es_revisor:
            q = q.where(Paper.estado_publicacion == estado)
        elif estado == "publicado":
            q = q.where(Paper.estado_publicacion == "publicado")
        else:
            # 'pendiente'/'rechazado' solo son visibles en los papers propios.
            q = q.where(mios).where(Paper.estado_publicacion == estado)
    elif not es_revisor:
        # Sin filtro de estado: publicados + los propios del autor.
        q = q.where(or_(Paper.estado_publicacion == "publicado", mios))
    else:
        # tutor/PI sin filtro: por defecto solo publicados.
        q = q.where(Paper.estado_publicacion == "publicado")

    if orden == "mas_antiguo":
        q = q.order_by(Paper.fecha_publicacion.asc())
    else:
        q = q.order_by(Paper.fecha_publicacion.desc())

    return list(db.scalars(q))


@router.get("/papers/{id_paper}", response_model=PaperDetailOut)
def detalle_paper(
    id_paper: int,
    current: Investigador = Depends(get_current_investigador),
    db: Session = Depends(get_db),
) -> PaperDetailOut:
    """Detalle de un paper, con sus reviews si el usuario tiene permiso."""
    paper = db.get(Paper, id_paper)
    if paper is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="El paper no existe."
        )

    es_autor = paper.id_investigador == current.id_investigador
    es_revisor = current.rol in ROLES_REVISORES

    # Un paper no publicado solo lo ven su autor y los tutores/PI del campo.
    if paper.estado_publicacion != "publicado" and not (es_autor or es_revisor):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Este paper aún no está publicado.",
        )

    reviews: list[PaperReviewOut] = []
    if _puede_ver_reviews(current, paper):
        filas = db.execute(
            select(Review, Investigador)
            .join(Investigador, Investigador.id_investigador == Review.id_investigador)
            .where(Review.id_paper == id_paper)
            .order_by(Review.fecha.desc())
        ).all()
        reviews = [
            PaperReviewOut(
                id_review=rev.id_review,
                id_investigador=rev.id_investigador,
                autor=inv.nombre_completo,
                comentario=rev.comentario,
                estado=rev.estado,
                fecha=rev.fecha,
            )
            for (rev, inv) in filas
        ]

    return PaperDetailOut(
        id_paper=paper.id_paper,
        id_rama=paper.id_rama,
        id_investigador=paper.id_investigador,
        titulo=paper.titulo,
        resumen=paper.resumen,
        autores=paper.autores,
        doi=paper.doi,
        url=paper.url,
        archivo=paper.archivo,
        fecha_publicacion=paper.fecha_publicacion,
        fecha_subida=paper.fecha_subida,
        estado_publicacion=paper.estado_publicacion,
        puede_revisar=es_revisor and paper.estado_publicacion == "pendiente",
        reviews=reviews,
    )


@router.post(
    "/papers/{id_paper}/revisar",
    response_model=PaperDetailOut,
    status_code=status.HTTP_201_CREATED,
)
def revisar_paper(
    id_paper: int,
    payload: RevisarPaperRequest,
    current: Investigador = Depends(get_current_investigador),
    db: Session = Depends(get_db),
) -> PaperDetailOut:
    """tutor/PI dictamina un paper; el veredicto actualiza estado_publicacion.

    aprobado → 'publicado', rechazado → 'rechazado', con_observaciones → sin cambio.
    """
    if current.rol not in ROLES_REVISORES:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Solo un tutor o PI puede revisar papers.",
        )

    paper = db.get(Paper, id_paper)
    if paper is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="El paper no existe."
        )

    if payload.estado not in VEREDICTOS_PAPER:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Veredicto inválido. Usa uno de: {', '.join(VEREDICTOS_PAPER)}.",
        )

    db.add(
        Review(
            id_paper=id_paper,
            id_metodo=None,
            id_investigador=current.id_investigador,
            comentario=payload.comentario,
            estado=payload.estado,
            fecha=datetime.now(),
        )
    )

    # Regla de publicación: el veredicto puede cambiar el estado del paper.
    if payload.estado == "aprobado":
        paper.estado_publicacion = "publicado"
    elif payload.estado == "rechazado":
        paper.estado_publicacion = "rechazado"
    # 'con_observaciones' deja el paper como estaba (sigue 'pendiente').

    db.commit()

    return detalle_paper(id_paper=id_paper, current=current, db=db)


# ---------------------------------------------------------------------------
# Bibliografía centralizada (Fuentes)
# ---------------------------------------------------------------------------

@router.get("/campo/{id_rama}/fuentes", response_model=list[FuenteOut])
def listar_fuentes(
    id_rama: int,
    busqueda: str | None = Query(default=None),
    tipo: str | None = Query(default=None),
    current: Investigador = Depends(get_current_investigador),
    db: Session = Depends(get_db),
) -> list[Fuente]:
    """Bibliografía del campo, con búsqueda libre y filtro por tipo."""
    _verificar_campo(db, current.id_investigador, id_rama)
    q = select(Fuente).where(Fuente.id_rama == id_rama)
    if busqueda:
        patron = f"%{busqueda}%"
        q = q.where(
            or_(
                Fuente.titulo.ilike(patron),
                Fuente.autores.ilike(patron),
                Fuente.editorial.ilike(patron),
            )
        )
    if tipo:
        if tipo not in TIPOS_FUENTE:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Tipo inválido. Usa uno de: {', '.join(TIPOS_FUENTE)}.",
            )
        q = q.where(Fuente.tipo == tipo)
    return list(db.scalars(q.order_by(Fuente.fecha_subida.desc())))


@router.post(
    "/campo/{id_rama}/fuentes",
    response_model=FuenteOut,
    status_code=status.HTTP_201_CREATED,
)
def crear_fuente(
    id_rama: int,
    payload: FuenteCreate,
    current: Investigador = Depends(get_current_investigador),
    db: Session = Depends(get_db),
) -> Fuente:
    """Agrega una fuente a la bibliografía del campo (archivo subido o enlace)."""
    _verificar_campo(db, current.id_investigador, id_rama)
    if payload.tipo not in TIPOS_FUENTE:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Tipo inválido. Usa uno de: {', '.join(TIPOS_FUENTE)}.",
        )
    fuente = Fuente(
        id_rama=id_rama,
        id_investigador=current.id_investigador,
        titulo=payload.titulo,
        tipo=payload.tipo,
        autores=payload.autores,
        editorial=payload.editorial,
        anio=payload.anio,
        isbn=payload.isbn,
        url=payload.url,
        archivo=payload.archivo,
        descripcion=payload.descripcion,
        fecha_subida=datetime.now(),
    )
    db.add(fuente)
    db.commit()
    db.refresh(fuente)
    return fuente
