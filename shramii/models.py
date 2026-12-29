from typing import Literal

from pydantic import BaseModel, ConfigDict, Field

Intent = Literal[
    "confirm", "cancel", "reschedule", "details", "question", "opt_out", "unavailable", "unknown"
]


class Extraction(BaseModel):
    model_config = ConfigDict(extra="forbid")
    language: Literal["en", "hi"] = "en"
    intent: Intent = "unknown"
    appliance_problem: str | None = None
    landmark: str | None = None
    preferred_slot: str | None = Field(None, pattern=r"^(09:00|11:00|14:00|16:00)$")
    urgency: Literal["normal", "urgent"] = "normal"
    question: str | None = None
    vague_time: bool = False


class Outcome(BaseModel):
    status: str
    reason: str
    response_text: str
    alternatives: list[str] = Field(default_factory=list)
    allocated_waitlist: str | None = None
    human_handoff: bool = False
