from shramii.messages import msg
from shramii.models import Outcome
from shramii.state import State


def human_handoff(state: State) -> State:
    reason = state.get("error", "Unclear case requires review.")
    e = state.get("extraction")
    urgent = e is not None and e.urgency == "urgent"
    return {
        "phase": "closed",
        "outcome": Outcome(
            status="escalated",
            reason=reason,
            response_text=msg("urgent" if urgent else "unknown", state.get("language", "en")),
            human_handoff=True,
        ),
    }
