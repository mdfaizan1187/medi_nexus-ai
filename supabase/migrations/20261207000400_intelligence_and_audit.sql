-- MediNexus AI | Migration 0004: forecasts, alerts, recommendations, simulations, audit
CREATE TABLE public.forecasts (
  id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  facility_id uuid NOT NULL REFERENCES public.facilities(id) ON DELETE RESTRICT,
  medicine_id uuid NOT NULL REFERENCES public.medicines(id) ON DELETE RESTRICT,
  forecast_date date NOT NULL,
  horizon_days integer NOT NULL CHECK (horizon_days > 0),
  predicted_demand numeric(14,3) NOT NULL CHECK (predicted_demand >= 0),
  lower_bound numeric(14,3) CHECK (lower_bound IS NULL OR lower_bound >= 0),
  upper_bound numeric(14,3) CHECK (upper_bound IS NULL OR upper_bound >= 0),
  model_name varchar(100) NOT NULL,
  model_version varchar(50) NOT NULL,
  metrics jsonb NOT NULL DEFAULT '{}'::jsonb,
  created_at timestamptz NOT NULL DEFAULT now(),
  CHECK (lower_bound IS NULL OR upper_bound IS NULL OR lower_bound <= upper_bound)
);

CREATE TABLE public.expiry_alerts (
  id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  batch_id uuid NOT NULL REFERENCES public.inventory_batches(id) ON DELETE RESTRICT,
  risk_level varchar(20) NOT NULL CHECK (risk_level IN ('low','medium','high','critical')),
  expected_wastage_quantity numeric(14,3) NOT NULL DEFAULT 0 CHECK (expected_wastage_quantity >= 0),
  explanation text,
  status varchar(20) NOT NULL DEFAULT 'open'
    CHECK (status IN ('open','acknowledged','resolved','dismissed')),
  evaluated_at timestamptz NOT NULL DEFAULT now(),
  created_at timestamptz NOT NULL DEFAULT now()
);

CREATE TABLE public.recommendations (
  id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  recommendation_type varchar(40) NOT NULL CHECK (recommendation_type IN
    ('redistribution','procurement','expiry_action','inventory_adjustment','monitoring')),
  priority varchar(20) NOT NULL CHECK (priority IN ('low','medium','high','critical')),
  facility_id uuid REFERENCES public.facilities(id) ON DELETE RESTRICT,
  medicine_id uuid REFERENCES public.medicines(id) ON DELETE RESTRICT,
  status varchar(25) NOT NULL DEFAULT 'pending'
    CHECK (status IN ('pending','accepted','rejected','completed','expired')),
  explanation text NOT NULL,
  evidence jsonb NOT NULL DEFAULT '{}'::jsonb,
  input_snapshot jsonb NOT NULL DEFAULT '{}'::jsonb,
  created_at timestamptz NOT NULL DEFAULT now(),
  reviewed_by uuid REFERENCES public.profiles(id) ON DELETE SET NULL,
  reviewed_at timestamptz
);

CREATE TABLE public.simulation_runs (
  id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  scenario_name varchar(150) NOT NULL,
  scenario_type varchar(40) NOT NULL,
  input_snapshot jsonb NOT NULL,
  results jsonb,
  status varchar(20) NOT NULL DEFAULT 'queued'
    CHECK (status IN ('queued','running','completed','failed')),
  created_by uuid REFERENCES public.profiles(id) ON DELETE SET NULL,
  created_at timestamptz NOT NULL DEFAULT now(),
  completed_at timestamptz
);

CREATE TABLE public.audit_logs (
  id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  actor_profile_id uuid REFERENCES public.profiles(id) ON DELETE SET NULL,
  action varchar(100) NOT NULL,
  entity_type varchar(100) NOT NULL,
  entity_id uuid,
  before_data jsonb,
  after_data jsonb,
  reason text,
  created_at timestamptz NOT NULL DEFAULT now()
);

CREATE INDEX forecasts_lookup_idx ON public.forecasts(facility_id, medicine_id, forecast_date DESC);
CREATE INDEX expiry_alerts_status_risk_idx ON public.expiry_alerts(status, risk_level);
CREATE INDEX recommendations_status_priority_idx ON public.recommendations(status, priority);
CREATE INDEX audit_logs_entity_idx ON public.audit_logs(entity_type, entity_id, created_at DESC);
CREATE INDEX simulations_created_idx ON public.simulation_runs(created_at DESC);
