from shramii.contracts import BookingStore
from shramii.messages import msg
from shramii.models import Outcome
from shramii.state import State


def decision_agent(state: State, store: BookingStore) -> State:
    lang = state.get("language", "en")
    intent = state.get("intent", "unknown")
    bid = state["booking_id"]
    try:
        if intent in ("opt_out", "opt_out_urgent"):
            store.opt_out(bid)
            urgent = intent == "opt_out_urgent"
            return {
                "phase": "closed",
                "outcome": Outcome(
                    status="escalated" if urgent else "opted_out",
                    reason="Do-not-call flag saved."
                    + (" Urgent appliance safety issue." if urgent else ""),
                    response_text=msg("urgent" if urgent else "opt_out", lang),
                    human_handoff=urgent,
                ),
            }
        result = store.apply(bid, intent, state.get("details", {}).get("preferred_slot"))
    except Exception as exc:
        return {
            "phase": "closed",
            "outcome": Outcome(
                status="failed",
                reason=f"Database operation not verified ({type(exc).__name__}).",
                response_text=msg("failed", lang),
                human_handoff=True,
            ),
        }
    status = result["status"]
    if status == "full":
        return {
            "phase": "details",
            "outcome": Outcome(
                status=status,
                reason=result["reason"],
                alternatives=result["alternatives"],
                response_text=msg(
                    "full", lang, alternatives=", ".join(result["alternatives"]) or "none"
                ),
            ),
        }
    return {
        "phase": "closed",
        "outcome": Outcome(
            status=status,
            reason=result["reason"],
            response_text=msg(status, lang, slot=result.get("slot")),
            allocated_waitlist=result.get("allocated_waitlist"),
            human_handoff=status == "failed",
        ),
    }
