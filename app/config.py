from pathlib import Path

from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    ADMIN_TOKEN: str = "change-me"
    WORKSPACE_ROOT: Path = Path(__file__).resolve().parents[3]
    DATABASE_FILE: Path = Path(__file__).resolve().parents[2] / "stock_picker_new.db"
    RESULT_CSV: Path = WORKSPACE_ROOT / "us_stock_picker_results.csv"
    ENGINE_SCRIPT: Path = WORKSPACE_ROOT / "main.py"

    class Config:
        env_file = str(Path(__file__).resolve().parents[3] / ".env")
        env_file_encoding = "utf-8"

    @property
    def database_url(self) -> str:
        return f"sqlite:///{self.DATABASE_FILE}"


settings = Settings()
