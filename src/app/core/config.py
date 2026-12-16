"""Environment based settings shared by the API and Alembic."""
from pydantic_settings import BaseSettings, SettingsConfigDict
from sqlalchemy import URL


class Settings(BaseSettings):
    db_host: str = "localhost"
    db_port: int = 3306
    db_name: str = "boutique"
    db_user: str = "boutique_app"
    db_password: str
    secret_key: str
    access_token_minutes: int = 60
    admin_email: str | None = None
    admin_password: str | None = None

    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    @property
    def database_url(self) -> URL:
        # URL.create keeps special characters in passwords safely encoded.
        return URL.create(
            "mysql+pymysql", username=self.db_user, password=self.db_password,
            host=self.db_host, port=self.db_port, database=self.db_name,
            query={"charset": "utf8mb4"},
        )

    @property
    def alembic_url_option(self) -> str:
        """Escape percent-encoded URL characters for Alembic ConfigParser."""
        return self.database_url.render_as_string(hide_password=False).replace("%", "%%")


settings = Settings()
