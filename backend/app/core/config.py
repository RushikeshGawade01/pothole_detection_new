from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    database_url: str = "sqlite:///./pothole.db"
    model_path: str = "../ml_model/artifacts/best.pt"
    upload_dir: str = "storage/uploads"
    output_dir: str = "storage/outputs"
    default_confidence_threshold: float = 0.30
    cors_allowed_origins: str = (
        "http://localhost:5173,"
        "http://127.0.0.1:5173,"
        "http://localhost:5174,"
        "http://127.0.0.1:5174"
    )

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        protected_namespaces=("settings_",),
    )

    @property
    def resolved_upload_dir(self) -> Path:
        return Path(self.upload_dir).resolve()

    @property
    def resolved_output_dir(self) -> Path:
        return Path(self.output_dir).resolve()

    @property
    def cors_origins(self) -> list[str]:
        return [
            origin.strip().rstrip("/")
            for origin in self.cors_allowed_origins.split(",")
            if origin.strip()
        ]


settings = Settings()
