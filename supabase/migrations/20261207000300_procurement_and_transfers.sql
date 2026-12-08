-- MediNexus AI | Migration 0003: suppliers, purchase orders, transfer workflow
CREATE TABLE public.suppliers (
  id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  name varchar(200) NOT NULL,
  contact_name varchar(150),
  email varchar(255),
  phone varchar(50),
  address text,
  average_lead_days integer NOT NULL DEFAULT 0 CHECK (average_lead_days >= 0),
  is_active boolean NOT NULL DEFAULT true,
  created_at timestamptz NOT NULL DEFAULT now(),
  updated_at timestamptz NOT NULL DEFAULT now()
);

CREATE TABLE public.purchase_orders (
  id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  supplier_id uuid NOT NULL REFERENCES public.suppliers(id) ON DELETE RESTRICT,
  facility_id uuid NOT NULL REFERENCES public.facilities(id) ON DELETE RESTRICT,
  order_number varchar(100) NOT NULL UNIQUE,
  status varchar(30) NOT NULL DEFAULT 'draft'
    CHECK (status IN ('draft','submitted','confirmed','partially_received','received','cancelled')),
  order_date date NOT NULL DEFAULT current_date,
  expected_delivery date,
  actual_delivery date,
  created_by uuid REFERENCES public.profiles(id) ON DELETE SET NULL,
  created_at timestamptz NOT NULL DEFAULT now(),
  updated_at timestamptz NOT NULL DEFAULT now(),
  CHECK (expected_delivery IS NULL OR expected_delivery >= order_date)
);

CREATE TABLE public.purchase_order_items (
  id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  purchase_order_id uuid NOT NULL REFERENCES public.purchase_orders(id) ON DELETE RESTRICT,
  medicine_id uuid NOT NULL REFERENCES public.medicines(id) ON DELETE RESTRICT,
  quantity_ordered numeric(14,3) NOT NULL CHECK (quantity_ordered > 0),
  quantity_received numeric(14,3) NOT NULL DEFAULT 0
    CHECK (quantity_received >= 0 AND quantity_received <= quantity_ordered),
  unit_price numeric(14,4) CHECK (unit_price IS NULL OR unit_price >= 0),
  created_at timestamptz NOT NULL DEFAULT now(),
  UNIQUE (purchase_order_id, medicine_id)
);

CREATE TABLE public.transfer_proposals (
  id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  source_facility_id uuid NOT NULL REFERENCES public.facilities(id) ON DELETE RESTRICT,
  destination_facility_id uuid NOT NULL REFERENCES public.facilities(id) ON DELETE RESTRICT,
  status varchar(30) NOT NULL DEFAULT 'proposed'
    CHECK (status IN ('proposed','approved','rejected','reserved','dispatched','partially_received','completed','cancelled')),
  priority varchar(20) NOT NULL DEFAULT 'medium'
    CHECK (priority IN ('low','medium','high','critical')),
  rationale text,
  proposed_by uuid REFERENCES public.profiles(id) ON DELETE SET NULL,
  reviewed_by uuid REFERENCES public.profiles(id) ON DELETE SET NULL,
  approved_at timestamptz,
  dispatched_at timestamptz,
  received_at timestamptz,
  created_at timestamptz NOT NULL DEFAULT now(),
  updated_at timestamptz NOT NULL DEFAULT now(),
  CHECK (source_facility_id <> destination_facility_id)
);

CREATE TABLE public.transfer_items (
  id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  transfer_proposal_id uuid NOT NULL REFERENCES public.transfer_proposals(id) ON DELETE RESTRICT,
  medicine_id uuid NOT NULL REFERENCES public.medicines(id) ON DELETE RESTRICT,
  batch_id uuid NOT NULL REFERENCES public.inventory_batches(id) ON DELETE RESTRICT,
  quantity_proposed numeric(14,3) NOT NULL CHECK (quantity_proposed > 0),
  quantity_approved numeric(14,3) CHECK (quantity_approved IS NULL OR quantity_approved >= 0),
  quantity_dispatched numeric(14,3) NOT NULL DEFAULT 0 CHECK (quantity_dispatched >= 0),
  quantity_received numeric(14,3) NOT NULL DEFAULT 0 CHECK (quantity_received >= 0),
  created_at timestamptz NOT NULL DEFAULT now(),
  CHECK (quantity_received <= quantity_dispatched)
);

CREATE INDEX purchase_orders_facility_status_idx ON public.purchase_orders(facility_id, status);
CREATE INDEX transfer_source_status_idx ON public.transfer_proposals(source_facility_id, status);
CREATE INDEX transfer_destination_status_idx ON public.transfer_proposals(destination_facility_id, status);
