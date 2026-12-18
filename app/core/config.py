from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    app_env: str = "development"
    database_url: str = "sqlite:///./incident.db"
    jwt_algorithm: str = "HS256"
    jwt_secret_key: str = "change-me-in-production-min-32-bytes-secret"
    jwt_expiration_minutes: int = 30
    log_level: str = "INFO"
    port: int = 8000


settings = Settings()
