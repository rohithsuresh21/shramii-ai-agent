import json

from langsmith import traceable

from shramii.config import Settings
from shramii.factory import create_system
from shramii.graph import AgentSystem
from shramii.memory import MemoryAudit, MemoryStore

CASES = [
    ("invalid key", ["7"]),
    ("no answer", ["no_answer"]),
    ("changed confirmation", ["1", "Actually, I will not be home", "cancel"]),
    ("vague time", ["1", "Come sometime after lunch, maybe"]),
    ("slot full", ["3", "problem: not cooling; landmark: school; 11 AM"]),
    ("urgent hazard", ["1", "There is a burning smell from the appliance"]),
    ("unknown cost", ["1", "How much will the repair cost?"]),
    ("do not call", ["1", "Do not call me again"]),
    ("confirmed visit", ["1", "problem: not cooling; landmark: school; 9 AM"]),
    ("rescheduled visit", ["3", "problem: not cooling; landmark: school; 2 PM"]),
    ("known FAQ", ["1", "What is the visit fee?"]),
]


class FailedExtractor:
    @traceable(name="simulated_model_timeout")
    def extract(self, text):
        raise TimeoutError("Intentional demo injection: model timeout")


def run_cases():
    cfg = Settings()
    results = []
    for name, inputs in CASES:
        s = create_system(
            Settings(provider=cfg.provider, model_name=cfg.model_name, storage="memory")
        )
        state, _ = s.start("B001")
        for text in inputs:
            state = s.turn(state, text)
        results.append(
            {
                "case": name,
                "inputs": inputs,
                "outcome": state["outcome"].model_dump(),
                "schedule": s.store.schedule(),
                "audit": s.audit.documents,
            }
        )
    s = AgentSystem(MemoryStore(), MemoryAudit(), FailedExtractor())
    state, _ = s.start("B001")
    state = s.turn(state, "1")
    state = s.turn(state, "problem: not cooling")
    results.append(
        {
            "case": "model timeout injection",
            "outcome": state["outcome"].model_dump(),
            "audit": s.audit.documents,
        }
    )
    return results


def main():
    for r in run_cases():
        print(json.dumps({"case": r["case"], **r["outcome"]}, ensure_ascii=False))


if __name__ == "__main__":
    main()
