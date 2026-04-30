from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
    )

    # Application
    APP_ENV: str = "development"
    APP_VERSION: str = "0.1.0"
    APP_PORT: int = 8000
    APP_HOST: str = "127.0.0.1"

    # Database
    DATABASE_URL: str = "sqlite+aiosqlite:///./pixesci.db"

    # AI — Ollama (dev backend)
    OLLAMA_HOST: str = "http://127.0.0.1:11434"
    OLLAMA_MODEL: str = "qwen2.5:7b-instruct-q4_K_M"
    OLLAMA_TIMEOUT: int = 120

    # AI — llama-cpp-python (production/air-gap backend)
    # Set LLAMA_MODEL_PATH to a GGUF file path to use embedded inference.
    # When set, this takes priority over Ollama.
    LLAMA_MODEL_PATH: str = ""

    # Artifacts
    ARTIFACTS_DIR: str = str(Path.home() / "AppData" / "Roaming" / "PixeSci" / "artifacts")

    # ELN connectors
    BENCHLING_API_KEY: str = ""
    BENCHLING_URL: str = ""
    ELABFTW_HOST: str = "http://localhost:3148"
    ELABFTW_API_KEY: str = ""
    SCINOTE_HOST: str = ""
    SCINOTE_API_KEY: str = ""

    # Generic LIMS
    LIMS_HOST: str = ""
    LIMS_API_KEY: str = ""
    LIMS_AUTH_TYPE: str = "api_key"

    # Logging
    LOG_LEVEL: str = "INFO"
    LOG_DIR: str = "./logs"

    @property
    def use_embedded_llm(self) -> bool:
        return bool(self.LLAMA_MODEL_PATH)

    @property
    def artifacts_path(self) -> Path:
        p = Path(self.ARTIFACTS_DIR)
        p.mkdir(parents=True, exist_ok=True)
        return p


settings = Settings()
