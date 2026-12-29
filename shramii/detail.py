from shramii.contracts import Extractor
from shramii.fixtures import SLOTS
from shramii.messages import msg
from shramii.models import Outcome
from shramii.rag import FAQRetriever
from shramii.state import State


def clarification(state, update, outcome):
    count = state.get("clarification_count", 0) + 1
    if count >= 3:
        return {
            **update,
            "clarification_count": count,
            "route": "human",
            "error": "Required details or intent remain unclear after three attempts.",
        }
    return {**update, "clarification_count": count, "route": "end", "outcome": outcome}


def detail_agent(state: State, extractor: Extractor, rag: FAQRetriever) -> State:
    text = state["customer_input"]
    lang = state.get("language", "en")
    try:
        e = extractor.extract(text)
    except Exception as exc:
        return {"route": "human", "error": f"Extraction failed ({type(exc).__name__})."}
    lang = e.language
    d = dict(state.get("details", {}))
    for key in ("appliance_problem", "landmark", "preferred_slot"):
        value = getattr(e, key)
        if value is not None:
            d[key] = value
    if e.vague_time:
        d.pop("preferred_slot", None)
    update = {"extraction": e, "language": lang, "details": d, "phase": "details"}
    if e.urgency == "urgent":
        if e.intent == "opt_out":
            update["intent"] = "opt_out_urgent"
            return {**update, "route": "decision"}
        return {**update, "route": "human", "error": "Urgent appliance safety issue."}
    if e.intent in ("opt_out", "cancel"):
        return {**update, "route": "decision", "intent": e.intent}
    if e.intent == "unavailable":
        d.pop("preferred_slot", None)
        return clarification(
            state,
            {**update, "intent": "unknown"},
            Outcome(
                status="clarify_intent",
                reason="Customer withdrew confirmation; no booking changed.",
                response_text=msg("unavailable", lang),
            ),
        )
    if e.intent == "question":
        result = rag.answer(text, lang)
        if not result:
            return {**update, "route": "human", "error": "FAQ has no verified answer."}
        answer, source = result
        if hasattr(extractor, "grounded_answer"):
            answer = extractor.grounded_answer(text, answer, source, lang)
        return {
            **update,
            "route": "end",
            "outcome": Outcome(
                status="faq_answer", reason=f"Retrieved FAQ source: {source}.", response_text=answer
            ),
        }
    intent = e.intent if e.intent in ("confirm", "reschedule") else state.get("intent", "unknown")
    update["intent"] = intent
    if e.vague_time:
        return clarification(
            state,
            update,
            Outcome(
                status="clarify_slot",
                reason="Time preference is ambiguous.",
                response_text=msg("vague", lang),
            ),
        )
    if intent not in ("confirm", "reschedule"):
        return clarification(
            state,
            update,
            Outcome(
                status="clarify_intent",
                reason="No explicit booking decision yet.",
                response_text=msg("unavailable", lang),
            ),
        )
    if not all(d.get(k) for k in ("appliance_problem", "landmark", "preferred_slot")):
        return clarification(
            state,
            update,
            Outcome(
                status="collect_details",
                reason="Required repair details missing.",
                response_text=msg("details", lang),
            ),
        )
    if d["preferred_slot"] not in SLOTS:
        return clarification(
            state,
            update,
            Outcome(
                status="clarify_slot", reason="Unsupported time.", response_text=msg("vague", lang)
            ),
        )
    return {**update, "route": "decision"}
