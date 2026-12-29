from shramii.config import Settings
from shramii.memory import MemoryStore, MemoryAudit
from shramii.postgres import PostgresStore
from shramii.mongo import MongoAudit
from shramii.extractor import build_extractor
from shramii.graph import AgentSystem

def create_system(settings=None):
    settings = settings or Settings()
    if settings.storage == "database":
        store = PostgresStore(settings.postgres_dsn)
        audit = MongoAudit(settings.mongo_uri,settings.mongo_database)
    elif settings.storage == "memory":
        store, audit = MemoryStore(), MemoryAudit()
    else:
        raise ValueError("STORAGE must be memory or database")
    return AgentSystem(store,audit,build_extractor(settings))
