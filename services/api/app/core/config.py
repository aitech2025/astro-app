from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_prefix="ASTRO_", extra="ignore")
    database_url: str = "postgresql+psycopg://astro:astro_dev_password@localhost:5432/astro"

settings = Settings()
