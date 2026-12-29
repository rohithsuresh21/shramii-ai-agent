import psycopg
from psycopg.rows import dict_row

from shramii.fixtures import tomorrow
from shramii.scheduler import schedule_action

LOCK = 722019


class PostgresStore:
    def __init__(self, dsn):
        self.dsn = dsn

    def connect(self):
        return psycopg.connect(self.dsn, row_factory=dict_row, connect_timeout=5)

    def booking(self, bid):
        with self.connect() as conn:
            row = conn.execute("SELECT * FROM visits WHERE booking_id=%s", (bid,)).fetchone()
            if row is None:
                raise KeyError(bid)
            return row

    def is_opted_out(self, bid):
        with self.connect() as conn:
            return conn.execute(
                "SELECT c.do_not_call FROM customers c JOIN visits v USING(customer_id) WHERE booking_id=%s",
                (bid,),
            ).fetchone()["do_not_call"]

    def opt_out(self, bid):
        with self.connect() as conn:
            conn.execute("SELECT pg_advisory_xact_lock(%s)", (LOCK,))
            conn.execute(
                "UPDATE customers SET do_not_call=true WHERE customer_id=(SELECT customer_id FROM visits WHERE booking_id=%s)",
                (bid,),
            )

    def apply(self, bid, action, slot=None):
        with self.connect() as conn:
            conn.execute("SELECT pg_advisory_xact_lock(%s)", (LOCK,))
            target = conn.execute(
                "SELECT * FROM visits WHERE booking_id=%s FOR UPDATE", (bid,)
            ).fetchone()
            if target is None:
                raise KeyError(bid)
            visits = conn.execute(
                "SELECT * FROM visits WHERE visit_date=%s FOR UPDATE", (target["visit_date"],)
            ).fetchall()
            waiting = conn.execute("SELECT * FROM waiting_list FOR UPDATE").fetchall()
            excluded = {
                r["customer_id"]
                for r in conn.execute(
                    "SELECT customer_id FROM customers WHERE do_not_call"
                ).fetchall()
            }
            updated, queue, result = schedule_action(visits, waiting, bid, action, slot, excluded)
            original = {v["booking_id"]: v for v in visits}
            for row in updated:
                if row == original.get(row["booking_id"]):
                    continue
                conn.execute(
                    """INSERT INTO visits (booking_id,customer_id,technician_id,visit_date,slot,status)
                    VALUES (%(booking_id)s,%(customer_id)s,%(technician_id)s,%(visit_date)s,%(slot)s,%(status)s)
                    ON CONFLICT (booking_id) DO UPDATE SET technician_id=EXCLUDED.technician_id,slot=EXCLUDED.slot,status=EXCLUDED.status""",
                    row,
                )
            for row in queue:
                conn.execute(
                    "UPDATE waiting_list SET status=%(status)s WHERE customer_id=%(customer_id)s",
                    row,
                )
        return result

    def record(self, event_id, bid, text, status):
        with self.connect() as conn:
            conn.execute(
                """INSERT INTO call_responses(event_id,booking_id,customer_input,status)
                VALUES (%s,%s,%s,%s) ON CONFLICT(event_id) DO NOTHING""",
                (event_id, bid, text, status),
            )

    def schedule(self):
        with self.connect() as conn:
            return conn.execute(
                "SELECT * FROM final_schedule WHERE visit_date=%s ORDER BY technician_id,slot",
                (tomorrow(),),
            ).fetchall()
