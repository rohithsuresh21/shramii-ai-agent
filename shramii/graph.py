import logging
from datetime import UTC, datetime
from uuid import uuid4

from langgraph.graph import END, START, StateGraph
from langsmith import traceable

from shramii.calling import calling_agent
from shramii.contracts import AuditStore, BookingStore, Extractor
from shramii.decision import decision_agent
from shramii.detail import detail_agent
from shramii.handoff import human_handoff
from shramii.messages import PROMPT
from shramii.models import Outcome
from shramii.rag import FAQRetriever
from shramii.state import State

logger = logging.getLogger(__name__)


class AgentSystem:
    def __init__(self, store: BookingStore, audit: AuditStore, extractor: Extractor):
        self.store, self.audit = store, audit
        faq = FAQRetriever()
        graph = StateGraph(State)
        graph.add_node("calling_agent", lambda state: calling_agent(state, store))
        graph.add_node("detail_agent", lambda state: detail_agent(state, extractor, faq))
        graph.add_node("decision_agent", lambda state: decision_agent(state, store))
        graph.add_node("human_handoff", human_handoff)
        graph.add_edge(START, "calling_agent")
        graph.add_conditional_edges(
            "calling_agent",
            lambda s: s["route"],
            {
                "detail": "detail_agent",
                "decision": "decision_agent",
                "human": "human_handoff",
                "end": END,
            },
        )
        graph.add_conditional_edges(
            "detail_agent",
            lambda s: s["route"],
            {"decision": "decision_agent", "human": "human_handoff", "end": END},
        )
        graph.add_edge("decision_agent", END)
        graph.add_edge("human_handoff", END)
        self.graph = graph.compile()

    def start(self, bid: str, language: str = "en") -> tuple[State, str]:
        self.store.booking(bid)
        if self.store.is_opted_out(bid):
            return {
                "booking_id": bid,
                "phase": "closed",
                "language": language,
                "details": {},
                "retry_count": 0,
            }, "Automated call suppressed: do-not-call."
        return {
            "booking_id": bid,
            "phase": "calling",
            "language": language,
            "details": {},
            "retry_count": 0,
        }, PROMPT[language]

    @traceable(name="customer_turn")
    def turn(self, state: State, text: str) -> State:
        base = {
            k: v
            for k, v in state.items()
            if k
            in (
                "booking_id",
                "phase",
                "language",
                "retry_count",
                "clarification_count",
                "intent",
                "details",
            )
        }
        base.update(event_id=str(uuid4()), customer_input=text)
        if base.get("phase") == "closed" and not self.store.is_opted_out(base["booking_id"]):
            raise ValueError("Conversation closed; start a new call.")
        try:
            result = self.graph.invoke(base)
            outcome = Outcome.model_validate(result["outcome"])
        except Exception as exc:
            logger.warning("Workflow failed: %s", type(exc).__name__)
            result = {
                **base,
                "phase": "closed",
                "outcome": Outcome(
                    status="failed",
                    reason=f"Workflow failure ({type(exc).__name__}).",
                    response_text="A human agent will review this case.",
                    human_handoff=True,
                ),
            }
            outcome = result["outcome"]
        doc = {
            "event_id": base["event_id"],
            "booking_id": base["booking_id"],
            "timestamp": datetime.now(UTC).isoformat(),
            "transcript": {"customer": text, "agent": outcome.response_text},
            "extracted_json": result["extraction"].model_dump()
            if result.get("extraction")
            else None,
            "details": result.get("details", {}),
            "outcome": outcome.model_dump(),
        }
        failures = []
        try:
            self.store.record(base["event_id"], base["booking_id"], text, outcome.status)
        except Exception as exc:
            logger.warning("SQL response log failed: %s", type(exc).__name__)
            failures.append(f"SQL response log: {type(exc).__name__}")
        try:
            self.audit.write(doc)
        except Exception as exc:
            logger.warning("Mongo audit failed: %s", type(exc).__name__)
            failures.append(f"Mongo audit: {type(exc).__name__}")
        if failures:
            result["audit_warning"] = "; ".join(failures)
        return result
