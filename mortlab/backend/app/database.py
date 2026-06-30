"""Motor SQLAlchemy, sesión y dependencia get_db.

IMPORTANTE: la base BASE_DATOS_1 y sus 14 tablas YA existen. Aquí NO se llama a
Base.metadata.create_all(): los modelos solo mapean tablas existentes.
"""
from collections.abc import Generator

from sqlalchemy import create_engine
from sqlalchemy.orm import DeclarativeBase, Session, sessionmaker

from app.config import settings

engine = create_engine(
    settings.database_url,
    pool_pre_ping=True,   # reconecta si MySQL cerró la conexión por inactividad
    pool_recycle=3600,
    echo=False,
)

SessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False)


class Base(DeclarativeBase):
    """Clase base declarativa para todos los modelos."""


def get_db() -> Generator[Session, None, None]:
    """Dependencia FastAPI: entrega una sesión y la cierra al terminar."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
