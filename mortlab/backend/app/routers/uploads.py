"""Subida de imágenes: POST /uploads/imagen.

Guarda el archivo en backend/uploads/ con un nombre único y devuelve la ruta
pública (/uploads/<nombre>) que el frontend usa para mostrar la imagen.
"""
import re
import uuid
from pathlib import Path

from fastapi import APIRouter, Depends, File, HTTPException, UploadFile, status

from app.auth.dependencies import get_current_investigador
from app.config import settings
from app.models.investigador import Investigador

router = APIRouter(prefix="/uploads", tags=["uploads"])

# Tipos de imagen admitidos y su extensión de archivo.
EXTENSIONES = {
    "image/jpeg": ".jpg",
    "image/png": ".png",
    "image/webp": ".webp",
    "image/gif": ".gif",
}
MAX_BYTES = 5 * 1024 * 1024  # 5 MB (imágenes)
MAX_BYTES_ARCHIVO = 25 * 1024 * 1024  # 25 MB (datasets/documentos)


def _extension_segura(nombre: str | None) -> str:
    """Extensión saneada del nombre original (alfanumérica, máx. 10 chars)."""
    if not nombre:
        return ""
    suf = Path(nombre).suffix.lower()
    suf = re.sub(r"[^a-z0-9.]", "", suf)
    return suf[:10]


@router.post("/imagen", status_code=status.HTTP_201_CREATED)
async def subir_imagen(
    archivo: UploadFile = File(...),
    _: Investigador = Depends(get_current_investigador),
) -> dict:
    """Recibe una imagen, la guarda y devuelve su ruta pública {"url": ...}."""
    ext = EXTENSIONES.get(archivo.content_type)
    if ext is None:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Formato no admitido. Usa JPG, PNG, WEBP o GIF.",
        )

    contenido = await archivo.read()
    if len(contenido) > MAX_BYTES:
        raise HTTPException(
            status_code=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE,
            detail="La imagen supera el máximo de 5 MB.",
        )

    destino_dir: Path = settings.uploads_dir
    destino_dir.mkdir(parents=True, exist_ok=True)
    nombre = f"{uuid.uuid4().hex}{ext}"
    (destino_dir / nombre).write_bytes(contenido)

    return {"url": f"/uploads/{nombre}"}


@router.post("/archivo", status_code=status.HTTP_201_CREATED)
async def subir_archivo(
    archivo: UploadFile = File(...),
    _: Investigador = Depends(get_current_investigador),
) -> dict:
    """Sube un archivo de cualquier tipo (dataset, informe…). Máx. 25 MB.

    Devuelve {"url": ruta, "nombre": nombre_original} para guardar en el documento.
    """
    contenido = await archivo.read()
    if len(contenido) > MAX_BYTES_ARCHIVO:
        raise HTTPException(
            status_code=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE,
            detail="El archivo supera el máximo de 25 MB.",
        )

    destino_dir: Path = settings.uploads_dir
    destino_dir.mkdir(parents=True, exist_ok=True)
    nombre = f"{uuid.uuid4().hex}{_extension_segura(archivo.filename)}"
    (destino_dir / nombre).write_bytes(contenido)

    return {"url": f"/uploads/{nombre}", "nombre": archivo.filename}
