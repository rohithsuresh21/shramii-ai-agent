from typing import TypedDict

from shramii.models import Extraction, Outcome


class State(TypedDict, total=False):
    booking_id: str
    event_id: str
    customer_input: str
    phase: str
    language: str
    retry_count: int
    clarification_count: int
    intent: str
    details: dict
    extraction: Extraction
    outcome: Outcome
    route: str
    error: str
    audit_warning: str
