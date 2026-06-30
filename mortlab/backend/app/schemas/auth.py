"""Esquemas Pydantic para autenticación."""
from pydantic import BaseModel, EmailStr, Field


class LoginRequest(BaseModel):
    """Credenciales enviadas por el frontend en JSON."""
    email: EmailStr
    password: str


class RegisterRequest(BaseModel):
    """Datos para dar de alta un investigador con email + contraseña."""
    nombre: str = Field(min_length=1, max_length=100)
    apellido: str = Field(min_length=1, max_length=100)
    email: EmailStr
    institucion: str | None = Field(default=None, max_length=200)
    password: str = Field(min_length=8, max_length=128)
    # Rol elegido en el alta. tutor/PI pueden aprobar papers y crear eventos.
    rol: str = "estudiante"


class GoogleLoginRequest(BaseModel):
    """ID token (credential) emitido por Google y enviado por el frontend."""
    credential: str


class Token(BaseModel):
    """Respuesta del login."""
    access_token: str
    token_type: str = "bearer"


class TokenData(BaseModel):
    """Contenido útil del JWT decodificado."""
    sub: int | None = None  # id_investigador
    email: str | None = None
    rol: str | None = None
