# Relational persistence

PostgreSQL is the authoritative source for booking state. The application does not delegate allocation to language-model output.

## Schema

| Object | Responsibility |
| --- | --- |
| `customers` | Identity and do-not-call flag |
| `technicians` | Service resources |
| `visits` | Booking, technician, date, slot and current status |
| `waiting_list` | Priority, preference and allocation status |
| `call_responses` | Per-turn event ID, input and disposition |
| `final_schedule` | Active visits, excluding cancellations |

The `active_technician_slot` partial unique index enforces one active visit per technician/date/slot. The `active_customer_visit` index prevents two simultaneous active reservations for the same customer and date. Both permit historical cancelled visits.

## Reservation transaction

The PostgreSQL adapter takes a transaction-scoped advisory lock, locks relevant records, runs the scheduler, writes updated visits and waitlist rows, and exits the transaction before returning success. A conflict or failed write does not generate a confirmed customer response.

## Inspect the schedule

```sql
SELECT technician_id, slot, booking_id, customer_id, status
FROM final_schedule
WHERE visit_date = (now() AT TIME ZONE 'Asia/Kolkata')::date + 1
ORDER BY technician_id, slot;
```

Additional queries are in [queries.sql](queries.sql). To create tables and seed fictional records, set `STORAGE=database` and run `python -m shramii.seed` after starting the Compose services.

For live integration verification, see [tests](../tests/README.md). No migration framework or production database user management is included.
