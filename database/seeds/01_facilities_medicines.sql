-- MediNexus AI — facilities and medicine catalog
-- Deterministic IDs make this file safe to rerun.

BEGIN;

WITH facility_seed AS (
    SELECT *
    FROM (VALUES
      ('10000000-0000-4000-8000-000000000001'::uuid, 'MediNexus Central Hospital - Bhopal', 'hospital', 'Arera Hills, Bhopal, Madhya Pradesh', 'Bhopal', 'Madhya Pradesh', '462011', 23.2330, 77.4340, 12000),
      ('10000000-0000-4000-8000-000000000002'::uuid, 'MediNexus City Hospital - Indore', 'hospital', 'Vijay Nagar, Indore, Madhya Pradesh', 'Indore', 'Madhya Pradesh', '452010', 22.7533, 75.8937, 10000),
      ('10000000-0000-4000-8000-000000000003'::uuid, 'MediNexus Regional Clinic - Jabalpur', 'clinic', 'Wright Town, Jabalpur, Madhya Pradesh', 'Jabalpur', 'Madhya Pradesh', '482002', 23.1667, 79.9333, 3500),
      ('10000000-0000-4000-8000-000000000004'::uuid, 'MediNexus District Hospital - Gwalior', 'hospital', 'Lashkar, Gwalior, Madhya Pradesh', 'Gwalior', 'Madhya Pradesh', '474001', 26.2183, 78.1828, 8000),
      ('10000000-0000-4000-8000-000000000005'::uuid, 'MediNexus Community Health Centre - Ujjain', 'clinic', 'Freeganj, Ujjain, Madhya Pradesh', 'Ujjain', 'Madhya Pradesh', '456010', 23.1765, 75.7885, 2500),
      ('10000000-0000-4000-8000-000000000006'::uuid, 'MediNexus District Clinic - Sagar', 'clinic', 'Civil Lines, Sagar, Madhya Pradesh', 'Sagar', 'Madhya Pradesh', '470001', 23.8388, 78.7378, 2200),
      ('10000000-0000-4000-8000-000000000007'::uuid, 'MediNexus Regional Hospital - Rewa', 'hospital', 'Allahabad Road, Rewa, Madhya Pradesh', 'Rewa', 'Madhya Pradesh', '486001', 24.5362, 81.3037, 6000),
      ('10000000-0000-4000-8000-000000000008'::uuid, 'MediNexus Community Clinic - Betul', 'clinic', 'Ganj, Betul, Madhya Pradesh', 'Betul', 'Madhya Pradesh', '460001', 21.9108, 77.9020, 1800)
    ) AS v(id, name, facility_type, address, city, state, postal_code, latitude, longitude, storage_capacity)
)
INSERT INTO public.facilities
(id, name, facility_type, address, city, state, postal_code, latitude, longitude, storage_capacity, is_active)
SELECT id, name, facility_type, address, city, state, postal_code, latitude, longitude, storage_capacity, TRUE
FROM facility_seed
ON CONFLICT (id) DO UPDATE SET
  name = EXCLUDED.name,
  facility_type = EXCLUDED.facility_type,
  address = EXCLUDED.address,
  city = EXCLUDED.city,
  state = EXCLUDED.state,
  postal_code = EXCLUDED.postal_code,
  latitude = EXCLUDED.latitude,
  longitude = EXCLUDED.longitude,
  storage_capacity = EXCLUDED.storage_capacity,
  is_active = TRUE;

WITH medicine_seed AS (
    SELECT *
    FROM (VALUES
      ('20000000-0000-4000-8000-000000000001'::uuid, 'Paracetamol 500 mg Tablet', 'Paracetamol', 'analgesic_antipyretic', 'tablet', 90, 'room_temperature', TRUE, 'Synthetic demo catalog item.'),
      ('20000000-0000-4000-8000-000000000002'::uuid, 'Paracetamol  syrup 250 mg/5 mL', 'Paracetamol', 'analgesic_antipyretic', 'bottle', 90, 'room_temperature', TRUE, 'Synthetic demo catalog item.'),
      ('20000000-0000-4000-8000-000000000003'::uuid, 'Ibuprofen 400 mg Tablet', 'Ibuprofen', 'analgesic_antipyretic', 'tablet', 90, 'room_temperature', FALSE, 'Synthetic demo catalog item.'),
      ('20000000-0000-4000-8000-000000000004'::uuid, 'Amoxicillin 500 mg Capsule', 'Amoxicillin', 'antibiotic', 'capsule', 180, 'room_temperature', TRUE, 'Synthetic demo catalog item.'),
      ('20000000-0000-4000-8000-000000000005'::uuid, 'Azithromycin 500 mg Tablet', 'Azithromycin', 'antibiotic', 'tablet', 180, 'room_temperature', TRUE, 'Synthetic demo catalog item.'),
      ('20000000-0000-4000-8000-000000000006'::uuid, 'Cefixime 200 mg Tablet', 'Cefixime', 'antibiotic', 'tablet', 180, 'room_temperature', TRUE, 'Synthetic demo catalog item.'),
      ('20000000-0000-4000-8000-000000000007'::uuid, 'Metformin 500 mg Tablet', 'Metformin', 'antidiabetic', 'tablet', 180, 'room_temperature', TRUE, 'Synthetic demo catalog item.'),
      ('20000000-0000-4000-8000-000000000008'::uuid, 'Glimepiride 1 mg Tablet', 'Glimepiride', 'antidiabetic', 'tablet', 180, 'room_temperature', FALSE, 'Synthetic demo catalog item.'),
      ('20000000-0000-4000-8000-000000000009'::uuid, 'Amlodipine 5 mg Tablet', 'Amlodipine', 'cardiovascular', 'tablet', 180, 'room_temperature', TRUE, 'Synthetic demo catalog item.'),
      ('20000000-0000-4000-8000-000000000010'::uuid, 'Losartan 50 mg Tablet', 'Losartan', 'cardiovascular', 'tablet', 180, 'room_temperature', FALSE, 'Synthetic demo catalog item.'),
      ('20000000-0000-4000-8000-000000000011'::uuid, 'Atorvastatin 10 mg Tablet', 'Atorvastatin', 'cardiovascular', 'tablet', 180, 'room_temperature', FALSE, 'Synthetic demo catalog item.'),
      ('20000000-0000-4000-8000-000000000012'::uuid, 'Omeprazole 20 mg Capsule', 'Omeprazole', 'gastrointestinal', 'capsule', 180, 'room_temperature', FALSE, 'Synthetic demo catalog item.'),
      ('20000000-0000-4000-8000-000000000013'::uuid, 'Pantoprazole 40 mg Tablet', 'Pantoprazole', 'gastrointestinal', 'tablet', 180, 'room_temperature', FALSE, 'Synthetic demo catalog item.'),
      ('20000000-0000-4000-8000-000000000014'::uuid, 'Ondansetron 4 mg Tablet', 'Ondansetron', 'gastrointestinal', 'tablet', 180, 'room_temperature', FALSE, 'Synthetic demo catalog item.'),
      ('20000000-0000-4000-8000-000000000015'::uuid, 'ORS Sachet', 'Oral Rehydration Salts', 'rehydration', 'sachet', 180, 'room_temperature', TRUE, 'Synthetic demo catalog item.'),
      ('20000000-0000-4000-8000-000000000016'::uuid, 'Zinc 20 mg Tablet', 'Zinc Sulfate', 'supplement', 'tablet', 180, 'room_temperature', TRUE, 'Synthetic demo catalog item.'),
      ('20000000-0000-4000-8000-000000000017'::uuid, 'Cetirizine 10 mg Tablet', 'Cetirizine', 'antihistamine', 'tablet', 180, 'room_temperature', FALSE, 'Synthetic demo catalog item.'),
      ('20000000-0000-4000-8000-000000000018'::uuid, 'Salbutamol Inhaler', 'Salbutamol', 'respiratory', 'inhaler', 180, 'room_temperature', TRUE, 'Synthetic demo catalog item.'),
      ('20000000-0000-4000-8000-000000000019'::uuid, 'Budesonide Respules 0.5 mg', 'Budesonide', 'respiratory', 'respule', 180, 'refrigerated', FALSE, 'Synthetic demo catalog item.'),
      ('20000000-0000-4000-8000-000000000020'::uuid, 'Insulin Regular 100 IU/mL', 'Human Insulin Regular', 'antidiabetic', 'vial', 90, 'refrigerated', TRUE, 'Synthetic demo catalog item.'),
      ('20000000-0000-4000-8000-000000000021'::uuid, 'Adrenaline 1 mg/mL Injection', 'Epinephrine', 'emergency', 'ampoule', 180, 'room_temperature', TRUE, 'Synthetic demo catalog item.'),
      ('20000000-0000-4000-8000-000000000022'::uuid, 'Normal Saline 0.9% 500 mL', 'Sodium Chloride', 'intravenous_fluid', 'bottle', 180, 'room_temperature', TRUE, 'Synthetic demo catalog item.'),
      ('20000000-0000-4000-8000-000000000023'::uuid, 'Dextrose 5% 500 mL', 'Dextrose', 'intravenous_fluid', 'bottle', 180, 'room_temperature', TRUE, 'Synthetic demo catalog item.'),
      ('20000000-0000-4000-8000-000000000024'::uuid, 'Iron Folic Acid Tablet', 'Ferrous Fumarate + Folic Acid', 'hematologic', 'tablet', 180, 'room_temperature', TRUE, 'Synthetic demo catalog item.')
    ) AS v(id, name, generic_name, category, unit, minimum_shelf_life_days, storage_type, is_essential, description)
)
INSERT INTO public.medicines
(id, name, generic_name, category, unit, minimum_shelf_life_days, storage_type, description, is_essential, is_active)
SELECT id, name, generic_name, category, unit, minimum_shelf_life_days, storage_type, description, is_essential, TRUE
FROM medicine_seed
ON CONFLICT (id) DO UPDATE SET
  name = EXCLUDED.name,
  generic_name = EXCLUDED.generic_name,
  category = EXCLUDED.category,
  unit = EXCLUDED.unit,
  minimum_shelf_life_days = EXCLUDED.minimum_shelf_life_days,
  storage_type = EXCLUDED.storage_type,
  description = EXCLUDED.description,
  is_essential = EXCLUDED.is_essential,
  is_active = TRUE;

COMMIT;
