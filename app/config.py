"""Configuración de la aplicación, leída desde variables de entorno."""

from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict
from sqlalchemy.engine import URL


class Settings(BaseSettings):
    # Lee variables de entorno y, si existe, un archivo .env local.
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    app_version: str = "0.1.0"

    postgres_host: str = "localhost"
    postgres_port: int = 5432
    postgres_db: str = "tareas_db"
    postgres_user: str = "tareas_user"
    # Sin valor por defecto a propósito: una contraseña nunca debe vivir en el código.
    postgres_password: str

    def database_url(self) -> URL:
        # URL.create escapa correctamente caracteres especiales de la contraseña.
        return URL.create(
            drivername="postgresql+psycopg",
            username=self.postgres_user,
            password=self.postgres_password,
            host=self.postgres_host,
            port=self.postgres_port,
            database=self.postgres_db,
        )


@lru_cache
def get_settings() -> Settings:
    return Settings()
