-- Tomorrow in the service's local timezone; pending visits are identified explicitly.
SELECT * FROM final_schedule
WHERE visit_date = (now() AT TIME ZONE 'Asia/Kolkata')::date + 1
ORDER BY technician_id, slot;

-- Inspect responses including invalid input and no answer.
SELECT booking_id, customer_input, status, created_at
FROM call_responses ORDER BY created_at;
