import logging
import re

from pydantic import BaseModel, ConfigDict

from shramii.config import Settings
from shramii.models import Extraction
from shramii.prompts import EXTRACTION_PROMPT, FAQ_PROMPT

logger = logging.getLogger(__name__)


class GroundedReply(BaseModel):
    model_config = ConfigDict(extra="forbid")
    source_id: str
    response_text: str


class MockExtractor:
    """Deterministic reference for demo/tests; not a language model."""

    def extract(self, text):
        t = text.casefold().strip()
        hi = bool(re.search(r"[\u0900-\u097f]", t)) or bool(
            re.search(r"\b(mera|meri|kal|baje|nahi|mat|kitna|paas|kar|raha|ghar|aana|jalne)\b", t)
        )
        e = Extraction(language="hi" if hi else "en")
        if any(
            s in t
            for s in (
                "burning smell",
                "smoke",
                "sparks",
                "electric shock",
                "जलने",
                "धुआं",
                "jalne",
                "chingaari",
            )
        ):
            e.urgency = "urgent"
            e.appliance_problem = text
        if any(
            s in t
            for s in (
                "do not call",
                "don't call",
                "stop calling",
                "फोन मत",
                "call mat",
                "dobara call",
            )
        ):
            e.intent = "opt_out"
        elif "not be home" in t or "won't be home" in t or "ghar par nahi" in t or "घर पर नहीं" in t:
            e.intent = "unavailable"
        elif any(s in t for s in ("cancel", "रद्द")):
            e.intent = "cancel"
        elif any(s in t for s in ("reschedule", "change slot", "बदल", "badal")):
            e.intent = "reschedule"
        elif any(
            s in t
            for s in (
                "how much",
                "cost",
                "fee",
                "charge",
                "warranty",
                "payment",
                "kitna",
                "शुल्क",
                "कितना",
                "वारंटी",
                "?",
            )
        ):
            e.intent = "question"
            e.question = text
        elif "confirm" in t or "पुष्टि" in t:
            e.intent = "confirm"
        else:
            e.intent = "details"
        if any(s in t for s in ("after lunch", "maybe", "sometime", "दोपहर के बाद", "baad")):
            e.vague_time = True
        else:
            for pattern, slot in [
                (r"\b(?:09:00|9\s*am|9\s*baje|9\s*बजे)\b", "09:00"),
                (r"\b(?:11:00|11\s*am|11\s*baje|11\s*बजे)\b", "11:00"),
                (r"\b(?:14:00|2\s*pm|2\s*baje|2\s*बजे)\b", "14:00"),
                (r"\b(?:16:00|4\s*pm|4\s*baje|4\s*बजे)\b", "16:00"),
            ]:
                if re.search(pattern, t):
                    e.preferred_slot = slot
                    break
        mark = re.search(
            r"(?:landmark\s*[:=]|near\s+|paas\s+|लैंडमार्क\s*[:=]|पास\s+)([^,;.!]+)", text, re.I
        )
        if mark:
            e.landmark = mark.group(1).strip()
        problem = re.search(r"(?:problem\s*[:=]|समस्या\s*[:=])\s*([^,;]+)", text, re.I)
        if problem:
            e.appliance_problem = problem.group(1).strip()
        elif any(
            s in t
            for s in ("not working", "not cooling", "leaking", "kaam nahi", "काम नहीं", "ठंडा नहीं")
        ):
            e.appliance_problem = re.split(r"[,;]", text)[0].strip()
        return e


class ModelExtractor:
    def __init__(self, settings: Settings):
        if settings.provider == "gemini":
            from langchain_google_genai import ChatGoogleGenerativeAI

            model = ChatGoogleGenerativeAI(
                model=settings.model_name, temperature=0, timeout=20, max_retries=1
            )
        elif settings.provider == "ollama":
            from langchain_ollama import ChatOllama

            model = ChatOllama(model=settings.model_name, temperature=0)
        else:
            raise ValueError("MODEL_PROVIDER must be mock, gemini or ollama")
        self.chain = EXTRACTION_PROMPT | model.with_structured_output(Extraction)
        self.faq_chain = FAQ_PROMPT | model.with_structured_output(GroundedReply)

    def extract(self, text):
        for attempt in range(2):
            try:
                return Extraction.model_validate(self.chain.invoke({"reply": text}))
            except Exception:
                if attempt:
                    raise

    def grounded_answer(self, question, answer, source_id, language):
        try:
            reply = GroundedReply.model_validate(
                self.faq_chain.invoke(
                    {
                        "question": question,
                        "context": answer,
                        "source_id": source_id,
                        "language": language,
                    }
                )
            )
            if reply.source_id == source_id and reply.response_text.strip() == answer.strip():
                return reply.response_text
        except Exception as exc:
            logger.warning("FAQ generation failed; using approved source: %s", type(exc).__name__)
        return answer


def build_extractor(settings):
    return MockExtractor() if settings.provider == "mock" else ModelExtractor(settings)
