from concurrent.futures import ThreadPoolExecutor

from shramii.config import Settings
from shramii.factory import create_system
from shramii.memory import MemoryStore


def test_seed_counts_and_unique_slots():
    s = MemoryStore()
    assert len(s.schedule()) == 10
    assert len(s.waiting) == 4
    assert len({r["technician_id"] for r in s.schedule()}) == 3
    assert len({(r["technician_id"], r["visit_date"], r["slot"]) for r in s.schedule()}) == 10


def test_confirm_persists_only_after_details():
    system = create_system(Settings(provider="mock", storage="memory"))
    state, _ = system.start("B001")
    state = system.turn(state, "1")
    assert system.store.booking("B001")["status"] == "pending"
    state = system.turn(state, "problem: not cooling; landmark: school; 9 AM")
    assert state["outcome"].status == "confirmed"
    assert system.store.booking("B001")["status"] == "confirmed"


def test_reschedule_fills_freed_slot():
    s = MemoryStore()
    result = s.apply("B001", "reschedule", "14:00")
    assert result["status"] == "rescheduled"
    assert result["allocated_waitlist"] == "W001"
    assert s.booking("WL-W001")["slot"] == "09:00"
    assert s.booking("B001")["slot"] == "14:00"


def test_concurrent_reschedules_do_not_double_book():
    s = MemoryStore()
    with ThreadPoolExecutor(2) as pool:
        results = list(pool.map(lambda b: s.apply(b, "reschedule", "14:00"), ["B001", "B005"]))
    assert sorted(r["status"] for r in results) == ["full", "rescheduled"]
    keys = [(v["technician_id"], v["visit_date"], v["slot"]) for v in s.schedule()]
    assert len(keys) == len(set(keys))


def test_waitlist_not_allocated_if_ineligible():
    s = MemoryStore()
    for w in s.waiting:
        w["preferred_slot"] = "16:00"
    result = s.apply("B001", "cancel")
    assert "allocated_waitlist" not in result
    assert len(s.schedule()) == 9
