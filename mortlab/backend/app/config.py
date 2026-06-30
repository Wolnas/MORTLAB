"""Configuración central de MORTLAB cargada desde variables de entorno (.env)."""
from functools import lru_cache
from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    # Base de datos
    db_host: str = "localhost"
    db_port: int = 3306
    db_user: str = "root"
    db_password: str = ""
    db_name: str = "BASE_DATOS_1"

    # JWT
    secret_key: str = "change-me"
    algorithm: str = "HS256"
    access_token_expire_minutes: int = 60

    # Google OAuth 2.0: Client ID de la consola de Google (audiencia del ID token)
    google_client_id: str = ""

    # CORS: cadena separada por comas en .env
    cors_origins: str = "http://localhost:5173"

    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8")

    @property
    def database_url(self) -> str:
        """URL de conexión SQLAlchemy hacia MySQL vía PyMySQL."""
        return (
            f"mysql+pymysql://{self.db_user}:{self.db_password}"
            f"@{self.db_host}:{self.db_port}/{self.db_name}?charset=utf8mb4"
        )

    @property
    def cors_origins_list(self) -> list[str]:
        return [o.strip() for o in self.cors_origins.split(",") if o.strip()]

    @property
    def uploads_dir(self) -> Path:
        """Carpeta backend/uploads donde se guardan las imágenes subidas."""
        return Path(__file__).resolve().parents[1] / "uploads"


@lru_cache
def get_settings() -> Settings:
    return Settings()


settings = get_settings()
