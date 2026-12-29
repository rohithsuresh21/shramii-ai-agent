import pytest

from shramii.config import Settings
from shramii.factory import create_system


@pytest.fixture
def system():
    return create_system(Settings(provider="mock", storage="memory"))


def begin(system, bid="B001", key="1"):
    state, _ = system.start(bid)
    return system.turn(state, key)


def test_01_wrong_key(system):
    result = begin(system, key="7")
    assert result["outcome"].status == "invalid_key"
    assert system.store.responses[-1]["customer_input"] == "7"
    assert result["retry_count"] == 1


def test_02_no_answer(system):
    result = begin(system, key="no_answer")
    assert result["outcome"].status == "callback"
    assert system.store.booking("B001")["status"] == "pending"
    assert system.store.responses[-1]["status"] == "callback"


def test_03_changed_confirmation(system):
    result = system.turn(begin(system), "Actually, I will not be home")
    assert result["outcome"].status == "clarify_intent"
    assert system.store.booking("B001")["status"] == "pending"
    result = system.turn(result, "cancel")
    assert result["outcome"].status == "cancelled"
    assert result["outcome"].allocated_waitlist == "W001"
    assert system.store.booking("WL-W001")["slot"] == "09:00"


def test_04_vague_time(system):
    result = system.turn(begin(system), "Come sometime after lunch, maybe")
    assert result["outcome"].status == "clarify_slot"
    assert system.store.booking("B001")["slot"] == "09:00"


def test_05_slot_full(system):
    result = system.turn(begin(system, key="3"), "Problem: not cooling; landmark: school; 11 AM")
    assert result["outcome"].status == "full"
    assert "11:00" not in result["outcome"].alternatives
    assert system.store.booking("B001")["slot"] == "09:00"


def test_06_burning_smell(system):
    result = system.turn(begin(system), "There is a burning smell from the appliance")
    assert result["outcome"].human_handoff
    assert "Stop using" in result["outcome"].response_text
    assert system.audit.escalations()[-1]["booking_id"] == "B001"


def test_07_unknown_cost(system):
    result = system.turn(begin(system), "How much will the repair cost?")
    assert result["outcome"].human_handoff
    assert "verified answer" in result["outcome"].response_text
    assert system.store.booking("B001")["status"] == "pending"


def test_08_opt_out(system):
    result = system.turn(begin(system), "Do not call me again")
    assert result["outcome"].status == "opted_out"
    assert system.store.is_opted_out("B001")
    _, prompt = system.start("B001")
    assert "suppressed" in prompt
