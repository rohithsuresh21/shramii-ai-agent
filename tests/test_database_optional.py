"""Integration test for a disposable, explicitly selected demo database."""

import os

import pytest

pytestmark = pytest.mark.skipif(
    os.getenv("RUN_DATABASE_TESTS") != "1",
    reason="Set RUN_DATABASE_TESTS=1 with disposable seeded services",
)


def test_live_postgres_mongo():
    from shramii.config import Settings
    from shramii.factory import create_system

    cfg = Settings(provider="mock", storage="database")
    assert cfg.postgres_dsn.endswith("/shramii_demo")
    assert cfg.mongo_database == "shramii_demo"
    s = create_system(cfg)
    assert len(s.store.schedule()) == 10
    a, _ = s.start("B001")
    a = s.turn(a, "2")
    assert a["outcome"].status == "cancelled"
    assert a["outcome"].allocated_waitlist == "W001"
    assert s.store.booking("WL-W001")["slot"] == "09:00"
    b, _ = s.start("B002")
    b = s.turn(b, "1")
    b = s.turn(b, "There is a burning smell")
    assert b["outcome"].human_handoff
    assert any(d["booking_id"] == "B002" for d in s.audit.escalations())
    keys = [(v["technician_id"], v["visit_date"], v["slot"]) for v in s.store.schedule()]
    assert len(keys) == len(set(keys))
