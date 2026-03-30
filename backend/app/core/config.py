from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    database_url: str = "mysql+pymysql://root:password@localhost:3306/pothole_db"
    model_path: str = "../ml_model/artifacts/best.pt"
    upload_dir: str = "storage/uploads"
    output_dir: str = "storage/outputs"
    default_confidence_threshold: float = 0.30

    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8")

    @property
    def resolved_upload_dir(self) -> Path:
        return Path(self.upload_dir).resolve()

    @property
    def resolved_output_dir(self) -> Path:
        return Path(self.output_dir).resolve()


settings = Settings()
