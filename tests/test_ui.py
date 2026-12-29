from pathlib import Path

from streamlit.testing.v1 import AppTest


def test_streamlit_conversation_smoke(monkeypatch):
    monkeypatch.setenv("MODEL_PROVIDER", "mock")
    monkeypatch.setenv("STORAGE", "memory")
    at = AppTest.from_file(str(Path(__file__).resolve().parents[1] / "app.py")).run()
    assert not at.exception
    at.button[0].click().run()
    assert not at.exception
    at.text_input[0].set_value("1")
    at.button[1].click().run()
    assert not at.exception
    assert any("appliance problem" in m.markdown[0].value for m in at.chat_message)
