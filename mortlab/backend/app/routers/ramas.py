"""Router de ramas científicas: /ramas/raices."""
from fastapi import APIRouter, Depends
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.auth.dependencies import get_current_investigador
from app.database import get_db
from app.models.rama_cientifica import RamaCientifica
from app.schemas.rama import RamaOut

router = APIRouter(prefix="/ramas", tags=["ramas"])


@router.get("/raices", response_model=list[RamaOut])
def listar_raices(
    db: Session = Depends(get_db),
    _=Depends(get_current_investigador),
) -> list[RamaCientifica]:
    """Lista las ramas raíz (nivel 1): Biología e Informática."""
    return list(
        db.scalars(
            select(RamaCientifica)
            .where(RamaCientifica.nivel == 1)
            .where(RamaCientifica.activo.is_(True))
            .order_by(RamaCientifica.id_rama)
        )
    )
