"""Runtime configuration shared by the CLI, simulator and service adapters."""

import os
from dataclasses import dataclass, field

from dotenv import load_dotenv

load_dotenv()


@dataclass(frozen=True)
class Settings:
    provider: str = field(default_factory=lambda: os.getenv("MODEL_PROVIDER", "mock"))
    model_name: str = field(default_factory=lambda: os.getenv("MODEL_NAME", "qwen3.5:2b"))
    storage: str = field(default_factory=lambda: os.getenv("STORAGE", "memory"))
    postgres_dsn: str = field(
        default_factory=lambda: os.getenv(
            "POSTGRES_DSN", "postgresql://shramii:shramii@localhost:5432/shramii_demo"
        )
    )
    mongo_uri: str = field(
        default_factory=lambda: os.getenv("MONGO_URI", "mongodb://localhost:27017")
    )
    mongo_database: str = field(default_factory=lambda: os.getenv("MONGO_DATABASE", "shramii_demo"))
