from typing import Literal
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    database_url: str = "postgresql+psycopg://postgres:postgres@localhost:5432/tickets"
    classifier_provider: Literal["stub", "LLM"] = "stub"
    LLM_api_key: str = ""
    LLM_model: str = ""


settings = Settings()