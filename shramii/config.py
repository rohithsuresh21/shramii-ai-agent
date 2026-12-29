import os
from dataclasses import dataclass
from dotenv import load_dotenv

load_dotenv()

@dataclass(frozen=True)
class Settings:
    provider: str = os.getenv("MODEL_PROVIDER", "mock")
    model_name: str = os.getenv("MODEL_NAME", "qwen3.5:2b")
    storage: str = os.getenv("STORAGE", "memory")
    postgres_dsn: str = os.getenv("POSTGRES_DSN", "postgresql://shramii:shramii@localhost:5432/shramii_demo")
    mongo_uri: str = os.getenv("MONGO_URI", "mongodb://localhost:27017")
    mongo_database: str = os.getenv("MONGO_DATABASE", "shramii_demo")
