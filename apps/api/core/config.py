from pydantic_settings import BaseSettings
from typing import Optional


class Settings(BaseSettings):
    app_name: str = "MissionGraph AI"
    version: str = "0.1.0"
    debug: bool = False

    database_url: str = "postgresql://missiongraph:missiongraph@db:5432/missiongraph"
    redis_url: str = "redis://redis:6379/0"

    secret_key: str = "dev-secret-key-change-in-production"
    algorithm: str = "HS256"
    access_token_expire_minutes: int = 480

    ai_mode: str = "mock"  # "mock" | "openai" | "azure"
    openai_api_key: Optional[str] = None
    openai_model: str = "gpt-4o"
    azure_openai_endpoint: Optional[str] = None
    azure_openai_key: Optional[str] = None
    azure_openai_deployment: Optional[str] = None

    max_evidence_per_finding: int = 10
    min_confidence_threshold: float = 0.3

    model_config = {"env_file": ".env"}


settings = Settings()
