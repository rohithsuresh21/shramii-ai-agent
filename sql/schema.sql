CREATE TABLE IF NOT EXISTS customers (
  customer_id text PRIMARY KEY,
  do_not_call boolean NOT NULL DEFAULT false
);
CREATE TABLE IF NOT EXISTS technicians (technician_id text PRIMARY KEY);
CREATE TABLE IF NOT EXISTS visits (
  booking_id text PRIMARY KEY,
  customer_id text NOT NULL REFERENCES customers,
  technician_id text NOT NULL REFERENCES technicians,
  visit_date date NOT NULL,
  slot text NOT NULL CHECK (slot IN ('09:00','11:00','14:00','16:00')),
  status text NOT NULL CHECK (status IN ('pending','confirmed','assigned','cancelled'))
);
CREATE UNIQUE INDEX IF NOT EXISTS active_technician_slot
  ON visits(technician_id, visit_date, slot) WHERE status <> 'cancelled';
CREATE UNIQUE INDEX IF NOT EXISTS active_customer_visit
  ON visits(customer_id, visit_date) WHERE status <> 'cancelled';
CREATE TABLE IF NOT EXISTS waiting_list (
  customer_id text PRIMARY KEY REFERENCES customers,
  priority integer NOT NULL,
  preferred_slot text CHECK (preferred_slot IN ('09:00','11:00','14:00','16:00')),
  status text NOT NULL CHECK (status IN ('waiting','allocated'))
);
CREATE TABLE IF NOT EXISTS call_responses (
  event_id text PRIMARY KEY,
  booking_id text NOT NULL REFERENCES visits,
  customer_input text NOT NULL,
  status text NOT NULL,
  created_at timestamptz NOT NULL DEFAULT now()
);
CREATE OR REPLACE VIEW final_schedule AS
SELECT technician_id, visit_date, slot, booking_id, customer_id, status
FROM visits WHERE status <> 'cancelled';
