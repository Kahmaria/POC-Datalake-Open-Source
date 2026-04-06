from pathlib import Path
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=Path(__file__).parent.parent / ".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    # Azure AI Foundry
    azure_openai_endpoint: str
    azure_openai_api_key: str
    azure_openai_deployment: str = "gpt-4.1-mini"

    # Trino
    trino_host: str = "http://0.0.0.0:8080"
    trino_user: str = "admin"
    trino_catalog: str = "hive"
    trino_query_timeout: int = 30
    trino_max_rows: int = 500


settings = Settings()
