-- MediNexus AI — 365 days of synthetic daily demand history
-- 8 facilities × 24 medicines × 365 days = 70,080 rows.
-- Historical dates end yesterday so there is no partial current-day record.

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
calendar AS (
  SELECT d::date AS consumption_date,
         (d::date - (CURRENT_DATE - 365))::integer AS day_index
  FROM generate_series(CURRENT_DATE - 365, CURRENT_DATE - 1, INTERVAL '1 day') AS g(d)
),
demand_rows AS (
  SELECT
    f.id AS facility_id,
    m.id AS medicine_id,
    c.consumption_date,
    -- Baseline is positive and medicine/facility-specific.
    GREATEST(
      1,
      ROUND(
        (
          (3 + (m.medicine_n % 13))
          * (0.75 + f.facility_n * 0.105)
          * (1 + 0.08 * SIN(c.day_index / 31.0))
          * CASE WHEN EXTRACT(ISODOW FROM c.consumption_date) IN (6, 7) THEN 0.92 ELSE 1.0 END
          * (0.94 + ((f.facility_n * 13 + m.medicine_n * 7 + c.day_index * 3) % 13) / 100.0)
        )::numeric,
        0
      )
    ) AS quantity_consumed
  FROM facility_ids f
  CROSS JOIN medicine_ids m
  CROSS JOIN calendar c
)
INSERT INTO public.daily_consumption
(id, facility_id, medicine_id, consumption_date, quantity_consumed)
SELECT
  md5('medinexus-demo-consumption-' || facility_id::text || '-' ||
      medicine_id::text || '-' || consumption_date::text)::uuid,
  facility_id,
  medicine_id,
  consumption_date,
  quantity_consumed
FROM demand_rows
ON CONFLICT (id) DO UPDATE SET
  facility_id = EXCLUDED.facility_id,
  medicine_id = EXCLUDED.medicine_id,
  consumption_date = EXCLUDED.consumption_date,
  quantity_consumed = EXCLUDED.quantity_consumed;

COMMIT;
