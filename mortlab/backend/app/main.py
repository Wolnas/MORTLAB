"""Punto de entrada de la API MORTLAB."""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

from app.config import settings
from app.routers import (
    auth,
    campo,
    explorar,
    investigadores,
    proyecto,
    ramas,
    uploads,
)

# Importa los modelos para registrar el mapeo (sin crear tablas: ya existen).
import app.models  # noqa: F401

app = FastAPI(
    title="MORTLAB API",
    description="SGDB para laboratorio de investigación científica.",
    version="0.1.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth.router)
app.include_router(investigadores.router)
app.include_router(ramas.router)
app.include_router(campo.router)
app.include_router(proyecto.router)
app.include_router(explorar.router)
app.include_router(uploads.router)

# Sirve las imágenes subidas en backend/uploads/ bajo /uploads/<nombre>.
settings.uploads_dir.mkdir(parents=True, exist_ok=True)
app.mount("/uploads", StaticFiles(directory=settings.uploads_dir), name="uploads")


@app.get("/", tags=["health"])
def root() -> dict:
    return {"app": "MORTLAB", "status": "ok"}


@app.get("/health", tags=["health"])
def health() -> dict:
    return {"status": "ok"}
