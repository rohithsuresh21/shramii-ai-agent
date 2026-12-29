from copy import deepcopy
from threading import RLock

from shramii.fixtures import fixture
from shramii.scheduler import schedule_action


class MemoryStore:
    def __init__(self):
        self.visits, self.waiting = fixture()
        self.opted_out = set()
        self.responses = []
        self.lock = RLock()

    def booking(self, bid):
        with self.lock:
            return deepcopy(next(v for v in self.visits if v["booking_id"] == bid))

    def is_opted_out(self, bid):
        with self.lock:
            return self.booking(bid)["customer_id"] in self.opted_out

    def opt_out(self, bid):
        with self.lock:
            self.opted_out.add(self.booking(bid)["customer_id"])

    def apply(self, bid, action, slot=None):
        with self.lock:
            self.visits, self.waiting, result = schedule_action(
                self.visits, self.waiting, bid, action, slot, self.opted_out
            )
            return result

    def record(self, event_id, bid, text, status):
        with self.lock:
            if not any(r["event_id"] == event_id for r in self.responses):
                self.responses.append(
                    dict(event_id=event_id, booking_id=bid, customer_input=text, status=status)
                )

    def schedule(self):
        with self.lock:
            return sorted(
                deepcopy([v for v in self.visits if v["status"] != "cancelled"]),
                key=lambda v: (v["technician_id"], v["slot"]),
            )


class MemoryAudit:
    def __init__(self):
        self.documents = []

    def write(self, document):
        self.documents.append(deepcopy(document))

    def escalations(self):
        return [d for d in self.documents if d["outcome"]["human_handoff"]]
