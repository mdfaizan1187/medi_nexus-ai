-- MediNexus AI — initial synthetic inventory snapshot
-- 8 facilities × 24 medicines × 2 batches = 384 batches.
-- No stock_transactions are fabricated: these are opening balances.

BEGIN;

WITH facility_ids AS (
  SELECT id, row_number() OVER (ORDER BY id) AS facility_n
  FROM public.facilities
  WHERE id BETWEEN '10000000-0000-4000-8000-000000000001'::uuid
               AND '10000000-0000-4000-8000-000000000008'::uuid
),
medicine_ids AS (
  SELECT id, row_number() OVER (ORDER BY id) AS medicine_n
  FROM public.medicines
  WHERE id BETWEEN '20000000-0000-4000-8000-000000000001'::uuid
               AND '20000000-0000-4000-8000-000000000024'::uuid
),
batch_rows AS (
  SELECT
    f.id AS facility_id,
    m.id AS medicine_id,
    f.facility_n,
    m.medicine_n,
    b.batch_n,
    md5('medinexus-demo-batch-' || f.id::text || '-' || m.id::text || '-' || b.batch_n::text)::uuid AS id,
    'MN-' || lpad(f.facility_n::text, 2, '0') || '-' ||
      lpad(m.medicine_n::text, 3, '0') || '-B' || b.batch_n::text AS batch_number,
    (80 + ((f.facility_n * 17 + m.medicine_n * 11 + b.batch_n * 23) % 220))::numeric AS quantity_received,
    (80 + ((f.facility_n * 17 + m.medicine_n * 11 + b.batch_n * 23) % 220))::numeric AS quantity_available,
    CASE WHEN b.batch_n = 1 THEN CURRENT_DATE + 60 ELSE CURRENT_DATE + 500 END AS expiry_date,
    CASE WHEN b.batch_n = 1 THEN NOW() - INTERVAL '120 days' ELSE NOW() - INTERVAL '35 days' END AS received_at,
    ROUND((2.5 + (m.medicine_n * 0.73) + (f.facility_n * 0.19))::numeric, 2) AS unit_cost,
    CASE WHEN b.batch_n = 1 THEN 'Main Store - FEFO Priority' ELSE 'Main Store - Reserve' END AS storage_location
  FROM facility_ids f
  CROSS JOIN medicine_ids m
  CROSS JOIN (VALUES (1), (2)) AS b(batch_n)
)
INSERT INTO public.inventory_batches
(id, facility_id, medicine_id, batch_number, quantity_received, quantity_available,
 expiry_date, received_at, unit_cost, storage_location, status)
SELECT id, facility_id, medicine_id, batch_number, quantity_received, quantity_available,
       expiry_date, received_at, unit_cost, storage_location, 'available'
FROM batch_rows
ON CONFLICT (id) DO UPDATE SET
  facility_id = EXCLUDED.facility_id,
  medicine_id = EXCLUDED.medicine_id,
  batch_number = EXCLUDED.batch_number,
  quantity_received = EXCLUDED.quantity_received,
  quantity_available = EXCLUDED.quantity_available,
  expiry_date = EXCLUDED.expiry_date,
  received_at = EXCLUDED.received_at,
  unit_cost = EXCLUDED.unit_cost,
  storage_location = EXCLUDED.storage_location,
  status = EXCLUDED.status;

COMMIT;
