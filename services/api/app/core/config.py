from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_prefix="ASTRO_", extra="ignore")
    database_url: str = "postgresql+psycopg://astro:astro@localhost:5432/astro"
    auth_issuer: str | None = None
    auth_audience: str | None = None
    auth_jwks_url: str | None = None
    # Draft rules have no reviewer. Turn this on only for internal previews, never in production.
    allow_draft_rules: bool = False

settings = Settings()
