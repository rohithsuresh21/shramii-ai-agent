from datetime import datetime, timedelta
from zoneinfo import ZoneInfo

SLOTS = ("09:00", "11:00", "14:00", "16:00")
TECHNICIANS = ("T01", "T02", "T03")


def tomorrow():
    return (datetime.now(ZoneInfo("Asia/Kolkata")) + timedelta(days=1)).date()


def fixture():
    day = tomorrow()
    visits = []
    for i in range(10):
        tech, slot = TECHNICIANS[i // 4], SLOTS[i % 4]
        visits.append(
            dict(
                booking_id=f"B{i + 1:03}",
                customer_id=f"C{i + 1:03}",
                technician_id=tech,
                visit_date=day,
                slot=slot,
                status="pending",
            )
        )
    waiting = [
        dict(customer_id=f"W{i:03}", priority=i, preferred_slot=None, status="waiting")
        for i in range(1, 5)
    ]
    return visits, waiting
