-- MediNexus AI — fictional suppliers
BEGIN;

INSERT INTO public.suppliers
(id, name, contact_name, email, phone, address, average_lead_days, is_active)
VALUES
('30000000-0000-4000-8000-000000000001', 'Central MedSupply Demo', 'Demo Contact 1', 'demo1@example.invalid', '+91-00000-00001', 'Bhopal, Madhya Pradesh', 4, TRUE),
('30000000-0000-4000-8000-000000000002', 'Aarogya Pharma Logistics Demo', 'Demo Contact 2', 'demo2@example.invalid', '+91-00000-00002', 'Indore, Madhya Pradesh', 6, TRUE),
('30000000-0000-4000-8000-000000000003', 'Narmada Medical Distributors Demo', 'Demo Contact 3', 'demo3@example.invalid', '+91-00000-00003', 'Jabalpur, Madhya Pradesh', 5, TRUE),
('30000000-0000-4000-8000-000000000004', 'Gwalior Essential Drugs Demo', 'Demo Contact 4', 'demo4@example.invalid', '+91-00000-00004', 'Gwalior, Madhya Pradesh', 7, TRUE),
('30000000-0000-4000-8000-000000000005', 'Malwa Healthcare Supply Demo', 'Demo Contact 5', 'demo5@example.invalid', '+91-00000-00005', 'Ujjain, Madhya Pradesh', 3, TRUE),
('30000000-0000-4000-8000-000000000006', 'Bundelkhand Pharma Network Demo', 'Demo Contact 6', 'demo6@example.invalid', '+91-00000-00006', 'Sagar, Madhya Pradesh', 8, TRUE),
('30000000-0000-4000-8000-000000000007', 'Vindhya MedTrade Demo', 'Demo Contact 7', 'demo7@example.invalid', '+91-00000-00007', 'Rewa, Madhya Pradesh', 7, TRUE),
('30000000-0000-4000-8000-000000000008', 'Satpura Medical Supply Demo', 'Demo Contact 8', 'demo8@example.invalid', '+91-00000-00008', 'Betul, Madhya Pradesh', 5, TRUE)
ON CONFLICT (id) DO UPDATE SET
  name = EXCLUDED.name,
  contact_name = EXCLUDED.contact_name,
  email = EXCLUDED.email,
  phone = EXCLUDED.phone,
  address = EXCLUDED.address,
  average_lead_days = EXCLUDED.average_lead_days,
  is_active = TRUE;

COMMIT;
