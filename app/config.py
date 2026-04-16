import os
from pathlib import Path

from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parents[1]
load_dotenv(BASE_DIR / ".env")

class Settings:
    def __init__(self) -> None:
        self.app_name = os.getenv("APP_NAME", "Recipe Extractor & Meal Planner")
        self.app_env = os.getenv("APP_ENV", "development")
        self.base_dir = BASE_DIR
        default_db_path = self.base_dir / "recipe_planner.db"
        self.database_url = os.getenv("DATABASE_URL", f"sqlite:///{default_db_path.as_posix()}")
        self.gemini_api_key = os.getenv("GEMINI_API_KEY")
        self.request_timeout_seconds = int(os.getenv("REQUEST_TIMEOUT_SECONDS", "20"))


settings = Settings()
