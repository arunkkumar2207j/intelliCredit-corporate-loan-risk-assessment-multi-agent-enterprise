from pathlib import Path
from pydantic_settings import BaseSettings, SettingsConfigDict
from pydantic import Field


BASE_DIR = Path(__file__).resolve().parent.parent


class Settings(BaseSettings):

    # ===== LLM KEYS =====
    groq_api_key: str = Field(default="", alias="GROQ_API_KEY")
    langchain_api_key: str = Field(default="", alias="LANGCHAIN_API_KEY")
    langchain_tracing_v2: str = Field(default="false", alias="LANGCHAIN_TRACING_V2")

    # --- New RAG & Groq Settings ---
    groq_model_name: str = Field(default="", alias="GROQ_MODEL_NAME")
    embedding_model: str = Field(default="", alias="EMBEDDING_MODEL")
    faiss_index_path: str = Field(default="", alias="FAISS_INDEX_PATH")

    # ===== APP SETTINGS =====
    app_name: str = "IntelliCredit Enterprise AI"
    log_level: str = "INFO"

    # ===== BUSINESS RULES =====
    approval_threshold: float = Field(default=75.0, alias="APPROVAL_THRESHOLD")
    manual_review_threshold: float = Field(default=50.0, alias="MANUAL_REVIEW_THRESHOLD")

    model_config = SettingsConfigDict(
        env_file=BASE_DIR / ".env",
        env_file_encoding="utf-8",
        extra="ignore"
    )


settings = Settings()