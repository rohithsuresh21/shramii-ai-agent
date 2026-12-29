import json
from pathlib import Path

from shramii.config import Settings
from shramii.factory import create_system
from shramii.models import Extraction
from shramii.rag import FAQRetriever


def system():
    return create_system(Settings(provider="mock", storage="memory"))


def test_hindi_extraction_and_response():
    s = system()
    a, _ = s.start("B001", "hi")
    a = s.turn(a, "1")
    a = s.turn(a, "समस्या: मशीन काम नहीं करती; लैंडमार्क: स्कूल; 11:00")
    assert a["extraction"].language == "hi"
    assert a["extraction"].landmark == "स्कूल"
    assert a["outcome"].status == "full"
    assert "समय" in a["outcome"].response_text


def test_known_faq_has_source():
    s = system()
    a, _ = s.start("B001")
    a = s.turn(a, "1")
    a = s.turn(a, "What is the visit fee?")
    assert a["outcome"].status == "faq_answer"
    assert "₹299" in a["outcome"].response_text
    assert "visit_fee" in a["outcome"].reason
    assert FAQRetriever().answer("exact repair cost?", "en") is None


def test_jsonl_examples_schema():
    rows = [
        json.loads(line)
        for line in (Path(__file__).resolve().parents[1] / "data/training.jsonl")
        .read_text()
        .splitlines()
    ]
    assert len(rows) == 10
    assert {Extraction.model_validate(r["output"]).language for r in rows} == {"hi", "en"}
