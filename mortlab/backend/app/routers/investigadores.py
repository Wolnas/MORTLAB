"""Router del investigador autenticado: /investigadores/me/campos."""
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.auth.dependencies import get_current_investigador
from app.database import get_db
from app.models.investigador import Investigador
from app.models.investigador_campo import InvestigadorCampo
from app.models.rama_cientifica import RamaCientifica
from app.schemas.perfil import PerfilOut, PerfilUpdate
from app.schemas.rama import CampoSelectionRequest, MisCamposOut

router = APIRouter(prefix="/investigadores", tags=["investigadores"])


def _perfil_out(
    db: Session, investigador: Investigador, current: Investigador
) -> PerfilOut:
    return PerfilOut(
        id_investigador=investigador.id_investigador,
        nombre=investigador.nombre,
        apellido=investigador.apellido,
        rol=investigador.rol,
        institucion=investigador.institucion,
        foto_perfil=investigador.foto_perfil,
        bio=investigador.bio,
        cv_archivo=investigador.cv_archivo,
        campos=_campos_de(db, investigador.id_investigador),
        es_mio=investigador.id_investigador == current.id_investigador,
    )


def _campos_de(db: Session, id_investigador: int) -> list[RamaCientifica]:
    """Ramas asignadas al investigador vía Investigador_Campo."""
    return list(
        db.scalars(
            select(RamaCientifica)
            .join(
                InvestigadorCampo,
                InvestigadorCampo.id_rama == RamaCientifica.id_rama,
            )
            .where(InvestigadorCampo.id_investigador == id_investigador)
            .order_by(RamaCientifica.id_rama)
        )
    )


@router.get("/me/campos", response_model=MisCamposOut)
def mis_campos(
    current: Investigador = Depends(get_current_investigador),
    db: Session = Depends(get_db),
) -> MisCamposOut:
    """Indica si el investigador autenticado ya tiene algún campo asignado."""
    campos = _campos_de(db, current.id_investigador)
    return MisCamposOut(has_campos=len(campos) > 0, campos=campos)


@router.post(
    "/me/campos",
    response_model=MisCamposOut,
    status_code=status.HTTP_201_CREATED,
)
def agregar_campo(
    payload: CampoSelectionRequest,
    current: Investigador = Depends(get_current_investigador),
    db: Session = Depends(get_db),
) -> MisCamposOut:
    """Asigna una rama raíz (nivel 1) al investigador autenticado.

    El investigador se identifica por el JWT, nunca por un id del cliente.
    """
    rama = db.get(RamaCientifica, payload.id_rama)
    if rama is None or not rama.activo:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="La rama indicada no existe.",
        )
    if rama.nivel != 1:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Solo puedes seleccionar una rama raíz (Biología o Informática).",
        )

    # Idempotente: si ya tiene ese campo, no insertamos de nuevo.
    existe = db.get(
        InvestigadorCampo,
        {"id_investigador": current.id_investigador, "id_rama": rama.id_rama},
    )
    if existe is None:
        db.add(
            InvestigadorCampo(
                id_investigador=current.id_investigador,
                id_rama=rama.id_rama,
            )
        )
        db.commit()

    campos = _campos_de(db, current.id_investigador)
    return MisCamposOut(has_campos=len(campos) > 0, campos=campos)


# ---------------------------------------------------------------------------
# Perfil (hoja de vida)
# ---------------------------------------------------------------------------

@router.get("/me/perfil", response_model=PerfilOut)
def mi_perfil(
    current: Investigador = Depends(get_current_investigador),
    db: Session = Depends(get_db),
) -> PerfilOut:
    """Perfil del investigador autenticado."""
    return _perfil_out(db, current, current)


@router.patch("/me/perfil", response_model=PerfilOut)
def actualizar_mi_perfil(
    payload: PerfilUpdate,
    current: Investigador = Depends(get_current_investigador),
    db: Session = Depends(get_db),
) -> PerfilOut:
    """Actualiza la foto, biografía y/o CV del propio perfil."""
    if payload.bio is not None:
        current.bio = payload.bio
    if payload.foto_perfil is not None:
        current.foto_perfil = payload.foto_perfil
    if payload.cv_archivo is not None:
        current.cv_archivo = payload.cv_archivo
    db.commit()
    db.refresh(current)
    return _perfil_out(db, current, current)


@router.get("/{id_investigador}/perfil", response_model=PerfilOut)
def perfil_investigador(
    id_investigador: int,
    current: Investigador = Depends(get_current_investigador),
    db: Session = Depends(get_db),
) -> PerfilOut:
    """Perfil público de un investigador por id."""
    investigador = db.get(Investigador, id_investigador)
    if investigador is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Investigador no encontrado."
        )
    return _perfil_out(db, investigador, current)
