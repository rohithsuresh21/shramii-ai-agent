import argparse
from pathlib import Path

from shramii.config import Settings
from shramii.fixtures import TECHNICIANS, fixture
from shramii.mongo import MongoAudit
from shramii.postgres import PostgresStore


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--reset", action="store_true")
    args = parser.parse_args()
    cfg = Settings()
    if (
        cfg.storage != "database"
        or not cfg.postgres_dsn.endswith("/shramii_demo")
        or cfg.mongo_database != "shramii_demo"
    ):
        raise SystemExit("Refusing seed outside explicitly selected shramii_demo databases.")
    store = PostgresStore(cfg.postgres_dsn)
    visits, waiting = fixture()
    with store.connect() as conn:
        conn.execute((Path(__file__).resolve().parents[1] / "sql/schema.sql").read_text())
        if args.reset:
            conn.execute("TRUNCATE call_responses, visits, waiting_list, customers, technicians")
        if conn.execute("SELECT count(*) AS n FROM visits").fetchone()["n"]:
            raise SystemExit(
                "Demo is already seeded; use --reset if you want to discard demo data."
            )
        for tech in TECHNICIANS:
            conn.execute("INSERT INTO technicians VALUES (%s)", (tech,))
        for row in visits + waiting:
            conn.execute("INSERT INTO customers(customer_id) VALUES (%s)", (row["customer_id"],))
        for row in visits:
            conn.execute(
                """INSERT INTO visits (booking_id,customer_id,technician_id,visit_date,slot,status)
                VALUES (%(booking_id)s,%(customer_id)s,%(technician_id)s,%(visit_date)s,%(slot)s,%(status)s)""",
                row,
            )
        for row in waiting:
            conn.execute(
                """INSERT INTO waiting_list(customer_id,priority,preferred_slot,status)
                VALUES (%(customer_id)s,%(priority)s,%(preferred_slot)s,%(status)s)""",
                row,
            )
    audit = MongoAudit(cfg.mongo_uri, cfg.mongo_database)
    if args.reset:
        audit.collection.delete_many({})
    print("Seeded 10 visits, 3 technicians and 4 waiting-list customers.")


if __name__ == "__main__":
    main()
