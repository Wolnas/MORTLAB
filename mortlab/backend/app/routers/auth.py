"""Router de autenticación: /auth/login, /auth/google (JWT) y /auth/me."""
from fastapi import APIRouter, Depends, HTTPException, status
from google.auth.exceptions import GoogleAuthError
from google.auth.transport import requests as google_requests
from google.oauth2 import id_token as google_id_token
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.auth.dependencies import get_current_investigador
from app.auth.security import create_access_token, hash_password, verify_password
from app.config import settings
from app.database import get_db
from app.models.investigador import ROLES_INVESTIGADOR, Investigador
from app.schemas.auth import (
    GoogleLoginRequest,
    LoginRequest,
    RegisterRequest,
    Token,
)
from app.schemas.investigador import InvestigadorOut

router = APIRouter(prefix="/auth", tags=["auth"])


def _issue_token(investigador: Investigador) -> Token:
    """Crea el JWT de sesión con los datos del investigador."""
    token = create_access_token(
        {
            "sub": str(investigador.id_investigador),
            "email": investigador.email,
            "rol": investigador.rol,
        }
    )
    return Token(access_token=token)


@router.post("/login", response_model=Token)
def login(payload: LoginRequest, db: Session = Depends(get_db)) -> Token:
    """Valida email + contraseña y devuelve un JWT de acceso."""
    investigador = db.scalar(
        select(Investigador).where(Investigador.email == payload.email)
    )

    # Mensaje genérico para no revelar si el email existe.
    invalid = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Correo o contraseña incorrectos",
    )
    if investigador is None or not investigador.password_hash:
        raise invalid
    if not verify_password(payload.password, investigador.password_hash):
        raise invalid
    if not investigador.activo:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN, detail="Usuario inactivo"
        )

    return _issue_token(investigador)


@router.post("/register", response_model=Token, status_code=status.HTTP_201_CREATED)
def register(payload: RegisterRequest, db: Session = Depends(get_db)) -> Token:
    """Da de alta un investigador con el rol elegido y devuelve el JWT de sesión."""
    existe = db.scalar(
        select(Investigador).where(Investigador.email == payload.email)
    )
    if existe is not None:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Este correo ya está registrado",
        )

    if payload.rol not in ROLES_INVESTIGADOR:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Rol inválido. Usa uno de: {', '.join(ROLES_INVESTIGADOR)}.",
        )

    investigador = Investigador(
        nombre=payload.nombre,
        apellido=payload.apellido,
        email=payload.email,
        institucion=payload.institucion,
        password_hash=hash_password(payload.password),
        rol=payload.rol,
        activo=True,
    )
    db.add(investigador)
    db.commit()
    db.refresh(investigador)

    return _issue_token(investigador)


@router.post("/google", response_model=Token)
def login_google(payload: GoogleLoginRequest, db: Session = Depends(get_db)) -> Token:
    """Inicia sesión con Google.

    Verifica el ID token contra Google, y si el correo no existe en
    Investigadores crea un registro nuevo (rol "estudiante"). En ambos casos
    devuelve el JWT normal de la sesión.
    """
    if not settings.google_client_id:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="El inicio de sesión con Google no está configurado.",
        )

    # Verifica firma, expiración, emisor y audiencia (nuestro Client ID).
    try:
        claims = google_id_token.verify_oauth2_token(
            payload.credential,
            google_requests.Request(),
            settings.google_client_id,
        )
    except (ValueError, GoogleAuthError):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Token de Google inválido.",
        )

    email = claims.get("email")
    if not email or not claims.get("email_verified", False):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="La cuenta de Google no tiene un correo verificado.",
        )

    investigador = db.scalar(
        select(Investigador).where(Investigador.email == email)
    )

    if investigador is None:
        # Alta automática como estudiante. Google suele enviar given/family name;
        # si no, usamos el nombre completo o el correo como respaldo.
        nombre = claims.get("given_name") or (claims.get("name") or email).split()[0]
        apellido = claims.get("family_name") or ""
        investigador = Investigador(
            nombre=nombre[:100],
            apellido=apellido[:100],
            email=email,
            rol="estudiante",
            activo=True,
        )
        db.add(investigador)
        db.commit()
        db.refresh(investigador)
    elif not investigador.activo:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN, detail="Usuario inactivo"
        )

    return _issue_token(investigador)


@router.get("/me", response_model=InvestigadorOut)
def me(current: Investigador = Depends(get_current_investigador)) -> Investigador:
    """Devuelve el investigador autenticado (verifica que el token funciona)."""
    return current
