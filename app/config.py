from typing import Literal
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    database_url: str = "postgresql+psycopg://postgres:postgres@localhost:5432/tickets"
    classifier_provider: Literal["stub", "gemini"] = "stub"
    gemini_api_key: str = ""
    gemini_model: str = "gemini-3.8-flash"


settings = Settings()