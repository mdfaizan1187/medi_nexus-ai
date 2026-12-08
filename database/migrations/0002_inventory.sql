-- MediNexus AI | Migration 0002: batches, ledger, consumption, reservations
CREATE TABLE public.inventory_batches (
  id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  facility_id uuid NOT NULL REFERENCES public.facilities(id) ON DELETE RESTRICT,
  medicine_id uuid NOT NULL REFERENCES public.medicines(id) ON DELETE RESTRICT,
  batch_number varchar(100) NOT NULL,
  quantity_received numeric(14,3) NOT NULL CHECK (quantity_received >= 0),
  quantity_available numeric(14,3) NOT NULL CHECK (quantity_available >= 0),
  expiry_date date NOT NULL,
  received_at timestamptz NOT NULL DEFAULT now(),
  unit_cost numeric(14,4) CHECK (unit_cost IS NULL OR unit_cost >= 0),
  storage_location varchar(150),
  status varchar(30) NOT NULL DEFAULT 'available'
    CHECK (status IN ('available','quarantined','recalled','depleted')),
  created_at timestamptz NOT NULL DEFAULT now(),
  updated_at timestamptz NOT NULL DEFAULT now(),
  UNIQUE (facility_id, medicine_id, batch_number),
  CHECK (quantity_available <= quantity_received)
);

CREATE TABLE public.stock_transactions (
  id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  facility_id uuid NOT NULL REFERENCES public.facilities(id) ON DELETE RESTRICT,
  medicine_id uuid NOT NULL REFERENCES public.medicines(id) ON DELETE RESTRICT,
  batch_id uuid REFERENCES public.inventory_batches(id) ON DELETE RESTRICT,
  transaction_type varchar(35) NOT NULL CHECK (transaction_type IN
    ('receipt','consumption','adjustment_in','adjustment_out','transfer_out','transfer_in',
     'write_off','reservation','reservation_release')),
  quantity numeric(14,3) NOT NULL CHECK (quantity > 0),
  reference_id uuid,
  reason text,
  performed_by uuid REFERENCES public.profiles(id) ON DELETE SET NULL,
  created_at timestamptz NOT NULL DEFAULT now()
);

CREATE TABLE public.daily_consumption (
  id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  facility_id uuid NOT NULL REFERENCES public.facilities(id) ON DELETE RESTRICT,
  medicine_id uuid NOT NULL REFERENCES public.medicines(id) ON DELETE RESTRICT,
  consumption_date date NOT NULL,
  quantity_consumed numeric(14,3) NOT NULL CHECK (quantity_consumed >= 0),
  source varchar(30) NOT NULL DEFAULT 'reported'
    CHECK (source IN ('reported','calculated','simulated')),
  created_at timestamptz NOT NULL DEFAULT now(),
  UNIQUE (facility_id, medicine_id, consumption_date)
);

CREATE TABLE public.inventory_reservations (
  id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  batch_id uuid NOT NULL REFERENCES public.inventory_batches(id) ON DELETE RESTRICT,
  quantity numeric(14,3) NOT NULL CHECK (quantity > 0),
  reservation_type varchar(30) NOT NULL CHECK (reservation_type IN ('transfer','local_use','other')),
  reference_id uuid,
  status varchar(20) NOT NULL DEFAULT 'active'
    CHECK (status IN ('active','released','fulfilled','cancelled')),
  expires_at timestamptz,
  created_at timestamptz NOT NULL DEFAULT now()
);

CREATE INDEX batches_facility_medicine_expiry_idx
  ON public.inventory_batches(facility_id, medicine_id, expiry_date);
CREATE INDEX stock_transactions_facility_date_idx
  ON public.stock_transactions(facility_id, created_at DESC);
CREATE INDEX consumption_facility_medicine_date_idx
  ON public.daily_consumption(facility_id, medicine_id, consumption_date);
CREATE INDEX reservations_batch_status_idx
  ON public.inventory_reservations(batch_id, status);
