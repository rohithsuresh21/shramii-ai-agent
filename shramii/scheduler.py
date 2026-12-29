from copy import deepcopy

from shramii.fixtures import SLOTS, TECHNICIANS


def schedule_action(visits, waiting, booking_id, action, slot=None, opted_out=()):
    """Pure planning function; callers persist changes while holding a transaction lock."""
    visits, waiting = deepcopy(visits), deepcopy(waiting)
    visit = next(v for v in visits if v["booking_id"] == booking_id)
    if visit["status"] == "cancelled":
        return (
            visits,
            waiting,
            {"status": "failed", "reason": "Booking already cancelled; manual review required."},
        )
    if action != "cancel" and visit["customer_id"] in opted_out:
        return (
            visits,
            waiting,
            {"status": "failed", "reason": "Customer has opted out; manual review required."},
        )
    day = visit["visit_date"]
    others = [
        v
        for v in visits
        if v["visit_date"] == day and v["status"] != "cancelled" and v["booking_id"] != booking_id
    ]
    occupied = {(v["technician_id"], v["slot"]) for v in others}
    old_tech, old_slot = visit["technician_id"], visit["slot"]
    freed = None
    if action == "cancel":
        visit["status"] = "cancelled"
        freed = (old_tech, old_slot)
        result = {
            "status": "cancelled",
            "reason": "Explicit cancellation released the reserved slot.",
        }
    else:
        slot = slot or old_slot
        if slot not in SLOTS:
            return visits, waiting, {"status": "failed", "reason": "Unsupported slot."}
        techs = (old_tech,) + tuple(t for t in TECHNICIANS if t != old_tech)
        tech = next((t for t in techs if (t, slot) not in occupied), None)
        if tech is None:
            alternatives = [s for s in SLOTS if any((t, s) not in occupied for t in techs)]
            return (
                visits,
                waiting,
                {
                    "status": "full",
                    "reason": "All technicians are occupied at the requested time.",
                    "alternatives": alternatives,
                },
            )
        visit.update(technician_id=tech, slot=slot, status="confirmed")
        changed = (tech, slot) != (old_tech, old_slot)
        if changed:
            freed = (old_tech, old_slot)
        result = {
            "status": "rescheduled" if changed else "confirmed",
            "reason": "Available slot verified and reserved."
            if changed
            else "Original slot confirmed.",
            "slot": slot,
        }
    if freed:
        active_customers = {
            v["customer_id"]
            for v in visits
            if v["visit_date"] == day and v["status"] != "cancelled"
        }
        eligible = sorted(
            (
                w
                for w in waiting
                if w["status"] == "waiting"
                and w["customer_id"] not in opted_out
                and w["customer_id"] not in active_customers
                and w["preferred_slot"] in (None, freed[1])
            ),
            key=lambda w: (w["priority"], w["customer_id"]),
        )
        if eligible:
            w = eligible[0]
            w["status"] = "allocated"
            visits.append(
                dict(
                    booking_id=f"WL-{w['customer_id']}",
                    customer_id=w["customer_id"],
                    technician_id=freed[0],
                    visit_date=day,
                    slot=freed[1],
                    status="assigned",
                )
            )
            result["allocated_waitlist"] = w["customer_id"]
            result["reason"] += (
                f" Freed slot assigned to {w['customer_id']} by waiting-list priority."
            )
    return visits, waiting, result
