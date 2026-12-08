-- MediNexus AI — post-seed validation
-- All queries are read-only.

SELECT 'facilities' AS table_name, COUNT(*) AS row_count
FROM public.facilities
WHERE id BETWEEN '10000000-0000-4000-8000-000000000001'::uuid
             AND '10000000-0000-4000-8000-000000000008'::uuid
UNION ALL
SELECT 'medicines', COUNT(*)
FROM public.medicines
WHERE id BETWEEN '20000000-0000-4000-8000-000000000001'::uuid
             AND '20000000-0000-4000-8000-000000000024'::uuid
UNION ALL
SELECT 'suppliers', COUNT(*)
FROM public.suppliers
WHERE id BETWEEN '30000000-0000-4000-8000-000000000001'::uuid
             AND '30000000-0000-4000-8000-000000000008'::uuid
UNION ALL
SELECT 'inventory_batches', COUNT(*)
FROM public.inventory_batches
WHERE batch_number LIKE 'MN-%'
UNION ALL
SELECT 'daily_consumption', COUNT(*)
FROM public.daily_consumption
WHERE facility_id BETWEEN '10000000-0000-4000-8000-000000000001'::uuid AND '10000000-0000-4000-8000-000000000008'::uuid
  AND medicine_id BETWEEN '20000000-0000-4000-8000-000000000001'::uuid AND '20000000-0000-4000-8000-000000000024'::uuid
  AND consumption_date BETWEEN CURRENT_DATE - 365 AND CURRENT_DATE - 1
UNION ALL
SELECT 'purchase_orders', COUNT(*)
FROM public.purchase_orders
WHERE order_number LIKE 'MN-DEMO-PO-%'
UNION ALL
SELECT 'purchase_order_items', COUNT(*)
FROM public.purchase_order_items
WHERE id BETWEEN '41000000-0000-4000-8000-000000000001'::uuid
             AND '41000000-0000-4000-8000-000000000008'::uuid;

-- Check for invalid inventory balances.
SELECT COUNT(*) AS invalid_inventory_rows
FROM public.inventory_batches
WHERE quantity_available < 0
   OR quantity_received < 0
   OR quantity_available > quantity_received;

-- Daily history coverage.
SELECT
  MIN(consumption_date) AS first_day,
  MAX(consumption_date) AS last_day,
  COUNT(*) AS consumption_rows,
  COUNT(DISTINCT facility_id) AS facilities_covered,
  COUNT(DISTINCT medicine_id) AS medicines_covered
FROM public.daily_consumption
WHERE facility_id BETWEEN '10000000-0000-4000-8000-000000000001'::uuid AND '10000000-0000-4000-8000-000000000008'::uuid
  AND medicine_id BETWEEN '20000000-0000-4000-8000-000000000001'::uuid AND '20000000-0000-4000-8000-000000000024'::uuid
  AND consumption_date BETWEEN CURRENT_DATE - 365 AND CURRENT_DATE - 1;

-- Facility/medicine pairs with missing historical records.
SELECT COUNT(*) AS pairs_without_history
FROM (
  SELECT f.id AS facility_id, m.id AS medicine_id
  FROM public.facilities f
  CROSS JOIN public.medicines m
  WHERE f.id BETWEEN '10000000-0000-4000-8000-000000000001'::uuid
                 AND '10000000-0000-4000-8000-000000000008'::uuid
    AND m.id BETWEEN '20000000-0000-4000-8000-000000000001'::uuid
                 AND '20000000-0000-4000-8000-000000000024'::uuid
) pairs
WHERE NOT EXISTS (
  SELECT 1
  FROM public.daily_consumption dc
  WHERE dc.facility_id = pairs.facility_id
    AND dc.medicine_id = pairs.medicine_id
    AND dc.consumption_date BETWEEN CURRENT_DATE - 365 AND CURRENT_DATE - 1
);
