from shramii.config import Settings


def test_settings_read_environment_at_instantiation(monkeypatch):
    monkeypatch.setenv("MODEL_PROVIDER", "ollama")
    monkeypatch.setenv("MODEL_NAME", "qwen3.5:2b")
    monkeypatch.setenv("STORAGE", "memory")

    cfg = Settings()

    assert cfg.provider == "ollama"
    assert cfg.model_name == "qwen3.5:2b"
    assert cfg.storage == "memory"
