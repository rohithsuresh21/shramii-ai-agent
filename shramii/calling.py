from shramii.contracts import BookingStore
from shramii.messages import msg
from shramii.models import Outcome
from shramii.state import State


def calling_agent(state: State, store: BookingStore) -> State:
    lang = state.get("language", "en")
    text = state["customer_input"].strip()
    if store.is_opted_out(state["booking_id"]):
        return {
            "route": "end",
            "phase": "closed",
            "outcome": Outcome(
                status="opted_out",
                reason="Customer opted out; automated call suppressed.",
                response_text=msg("opt_out", lang),
            ),
        }
    if not text or text.casefold() == "no_answer":
        return {
            "route": "end",
            "phase": "closed",
            "outcome": Outcome(
                status="callback",
                reason="No answer; retain booking and queue callback.",
                response_text=msg("callback", lang),
            ),
        }
    if text == "2":
        return {"route": "decision", "intent": "cancel"}
    if text in ("1", "3"):
        return {
            "route": "end",
            "phase": "details",
            "intent": "confirm" if text == "1" else "reschedule",
            "outcome": Outcome(
                status="collect_details",
                reason="Customer confirmed intent; collect repair details.",
                response_text=msg("details", lang),
            ),
        }
    if text.isdigit():
        retries = state.get("retry_count", 0) + 1
        if retries >= 3:
            return {"route": "human", "retry_count": retries, "error": "Repeated invalid key."}
        return {
            "route": "end",
            "retry_count": retries,
            "outcome": Outcome(
                status="invalid_key",
                reason="Invalid DTMF key; retry.",
                response_text=msg("invalid", lang),
            ),
        }
    return {"route": "detail"}
