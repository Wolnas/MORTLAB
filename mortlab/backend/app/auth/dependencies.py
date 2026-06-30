"""Dependencias de autenticación/autorización para los endpoints protegidos."""
from collections.abc import Iterable

from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy.orm import Session

from app.auth.security import decode_access_token
from app.database import get_db
from app.models.investigador import Investigador

# tokenUrl apunta al endpoint de login (para el botón "Authorize" de /docs).
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="auth/login")

_credentials_exc = HTTPException(
    status_code=status.HTTP_401_UNAUTHORIZED,
    detail="Credenciales inválidas o token expirado",
    headers={"WWW-Authenticate": "Bearer"},
)


def get_current_investigador(
    token: str = Depends(oauth2_scheme),
    db: Session = Depends(get_db),
) -> Investigador:
    """Resuelve el investigador autenticado a partir del JWT."""
    payload = decode_access_token(token)
    if payload is None or payload.get("sub") is None:
        raise _credentials_exc

    investigador = db.get(Investigador, int(payload["sub"]))
    if investigador is None or not investigador.activo:
        raise _credentials_exc
    return investigador


def require_roles(*roles: str):
    """Factory de dependencia: exige que el rol del investigador esté permitido.

    Uso:  dependencies=[Depends(require_roles("PI", "tutor"))]
    """
    allowed: Iterable[str] = roles

    def checker(
        current: Investigador = Depends(get_current_investigador),
    ) -> Investigador:
        if current.rol not in allowed:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="No tienes permisos para esta acción",
            )
        return current

    return checker
