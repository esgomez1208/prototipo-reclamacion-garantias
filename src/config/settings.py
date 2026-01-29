from pydantic import BaseModel
from dotenv import load_dotenv
import os, yaml

load_dotenv()

class AppSettings(BaseModel):
    environment: str = os.getenv("ENV", "local")
    db_url: str = os.getenv("DB_URL", "sqlite:///./cases.db")
    rules_path: str = os.getenv("RULES_PATH", "src/config/validation_rules.yaml")

def load_rules(path: str) -> dict:
    with open(path, "r", encoding="utf-8") as f:
        return yaml.safe_load(f)