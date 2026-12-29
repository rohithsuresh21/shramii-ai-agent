from shramii.config import Settings
from shramii.factory import create_system


def system():
    return create_system(Settings(provider="mock", storage="memory"))


def test_retry_bound():
    s = system()
    a, _ = s.start("B001")
    for _ in range(3):
        a = s.turn(a, "7")
    assert a["outcome"].human_handoff
    assert len(s.store.responses) == 3


def test_extractor_failure_handoff():
    s = system()

    class Broken:
        def extract(self, text):
            raise TimeoutError("simulated model failure")

    from shramii.graph import AgentSystem

    s = AgentSystem(s.store, s.audit, Broken())
    a, _ = s.start("B001")
    a = s.turn(a, "1")
    a = s.turn(a, "details")
    assert a["outcome"].human_handoff
    assert "TimeoutError" in a["outcome"].reason


def test_failed_database_confirmation_not_announced():
    s = system()

    def broken(*args):
        raise RuntimeError("simulated transaction failure")

    s.store.apply = broken
    a, _ = s.start("B001")
    a = s.turn(a, "1")
    a = s.turn(a, "problem: not cooling; landmark: school; 9 AM")
    assert a["outcome"].status == "failed"
    assert a["outcome"].human_handoff
    assert "confirmed" not in a["outcome"].response_text


def test_audit_failure_visible_after_commit():
    s = system()

    def broken(*args):
        raise RuntimeError("simulated Mongo failure")

    s.audit.write = broken
    a, _ = s.start("B001")
    a = s.turn(a, "2")
    assert a["outcome"].status == "cancelled"
    assert "Mongo audit" in a["audit_warning"]


def test_repeated_ambiguous_details_handoff():
    s = system()
    a, _ = s.start("B001")
    a = s.turn(a, "1")
    for _ in range(3):
        a = s.turn(a, "maybe after lunch")
    assert a["outcome"].human_handoff
    assert "unclear" in a["outcome"].reason


def test_key_cancel_after_initial_confirmation():
    s = system()
    a, _ = s.start("B001")
    a = s.turn(a, "1")
    a = s.turn(a, "2")
    assert a["outcome"].status == "cancelled"
