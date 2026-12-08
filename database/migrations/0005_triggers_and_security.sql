-- MediNexus AI | Migration 0005: timestamp triggers and initial RLS baseline
DO $$
DECLARE
  t text;
BEGIN
  FOREACH t IN ARRAY ARRAY[
    'facilities','profiles','medicines','inventory_batches',
    'suppliers','purchase_orders','transfer_proposals'
  ]
  LOOP
    EXECUTE format('CREATE TRIGGER %I BEFORE UPDATE ON public.%I
      FOR EACH ROW EXECUTE FUNCTION public.set_updated_at()', t || '_updated_at', t);
  END LOOP;
END $$;

-- Enable RLS on application tables.
ALTER TABLE public.facilities ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.profiles ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.medicines ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.inventory_batches ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.stock_transactions ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.daily_consumption ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.inventory_reservations ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.suppliers ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.purchase_orders ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.purchase_order_items ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.transfer_proposals ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.transfer_items ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.forecasts ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.expiry_alerts ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.recommendations ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.simulation_runs ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.audit_logs ENABLE ROW LEVEL SECURITY;

-- Helper: current user's active profile.
CREATE OR REPLACE FUNCTION public.current_profile()
RETURNS TABLE(profile_id uuid, user_role text, user_facility_id uuid)
LANGUAGE sql STABLE SECURITY DEFINER
SET search_path = public
AS $$
  SELECT p.id, p.role::text, p.facility_id
  FROM public.profiles p
  WHERE p.auth_user_id = auth.uid() AND p.is_active = true
  LIMIT 1;
$$;

-- A user may read their own profile; network admins can read all profiles.
CREATE POLICY profiles_select_own_or_admin ON public.profiles
FOR SELECT TO authenticated
USING (
  auth_user_id = auth.uid()
  OR EXISTS (SELECT 1 FROM public.current_profile() cp WHERE cp.user_role = 'network_admin')
);

-- Facility access: network admins see all; facility users see their assigned facility.
CREATE POLICY facilities_select_scope ON public.facilities
FOR SELECT TO authenticated
USING (
  EXISTS (SELECT 1 FROM public.current_profile() cp
          WHERE cp.user_role = 'network_admin' OR cp.user_facility_id = facilities.id)
);

-- Medicines are network reference data; authenticated users can read active medicines.
CREATE POLICY medicines_select_authenticated ON public.medicines
FOR SELECT TO authenticated USING (is_active = true);

-- Facility-scoped reads for operational data.
CREATE POLICY batches_select_scope ON public.inventory_batches
FOR SELECT TO authenticated
USING (EXISTS (SELECT 1 FROM public.current_profile() cp
  WHERE cp.user_role = 'network_admin' OR cp.user_facility_id = inventory_batches.facility_id));

CREATE POLICY transactions_select_scope ON public.stock_transactions
FOR SELECT TO authenticated
USING (EXISTS (SELECT 1 FROM public.current_profile() cp
  WHERE cp.user_role = 'network_admin' OR cp.user_facility_id = stock_transactions.facility_id));

CREATE POLICY consumption_select_scope ON public.daily_consumption
FOR SELECT TO authenticated
USING (EXISTS (SELECT 1 FROM public.current_profile() cp
  WHERE cp.user_role = 'network_admin' OR cp.user_facility_id = daily_consumption.facility_id));

CREATE POLICY reservations_select_scope ON public.inventory_reservations
FOR SELECT TO authenticated
USING (EXISTS (
  SELECT 1 FROM public.inventory_batches b, public.current_profile() cp
  WHERE b.id = inventory_reservations.batch_id
    AND (cp.user_role = 'network_admin' OR cp.user_facility_id = b.facility_id)
));

CREATE POLICY suppliers_select_authenticated ON public.suppliers
FOR SELECT TO authenticated USING (true);

CREATE POLICY purchase_orders_select_scope ON public.purchase_orders
FOR SELECT TO authenticated
USING (EXISTS (SELECT 1 FROM public.current_profile() cp
  WHERE cp.user_role = 'network_admin' OR cp.user_facility_id = purchase_orders.facility_id));

CREATE POLICY purchase_order_items_select_scope ON public.purchase_order_items
FOR SELECT TO authenticated
USING (EXISTS (
  SELECT 1 FROM public.purchase_orders po, public.current_profile() cp
  WHERE po.id = purchase_order_items.purchase_order_id
    AND (cp.user_role = 'network_admin' OR cp.user_facility_id = po.facility_id)
));

CREATE POLICY transfers_select_scope ON public.transfer_proposals
FOR SELECT TO authenticated
USING (EXISTS (SELECT 1 FROM public.current_profile() cp
  WHERE cp.user_role = 'network_admin'
     OR cp.user_facility_id = transfer_proposals.source_facility_id
     OR cp.user_facility_id = transfer_proposals.destination_facility_id));

CREATE POLICY transfer_items_select_scope ON public.transfer_items
FOR SELECT TO authenticated
USING (EXISTS (
  SELECT 1 FROM public.transfer_proposals tp, public.current_profile() cp
  WHERE tp.id = transfer_items.transfer_proposal_id
    AND (cp.user_role = 'network_admin'
      OR cp.user_facility_id = tp.source_facility_id
      OR cp.user_facility_id = tp.destination_facility_id)
));

CREATE POLICY forecasts_select_scope ON public.forecasts
FOR SELECT TO authenticated
USING (EXISTS (SELECT 1 FROM public.current_profile() cp
  WHERE cp.user_role = 'network_admin' OR cp.user_facility_id = forecasts.facility_id));

CREATE POLICY expiry_alerts_select_scope ON public.expiry_alerts
FOR SELECT TO authenticated
USING (EXISTS (
  SELECT 1 FROM public.inventory_batches b, public.current_profile() cp
  WHERE b.id = expiry_alerts.batch_id
    AND (cp.user_role = 'network_admin' OR cp.user_facility_id = b.facility_id)
));

CREATE POLICY recommendations_select_scope ON public.recommendations
FOR SELECT TO authenticated
USING (facility_id IS NULL OR EXISTS (SELECT 1 FROM public.current_profile() cp
  WHERE cp.user_role = 'network_admin' OR cp.user_facility_id = recommendations.facility_id));

CREATE POLICY simulations_select_own_or_admin ON public.simulation_runs
FOR SELECT TO authenticated
USING (created_by IN (SELECT profile_id FROM public.current_profile())
  OR EXISTS (SELECT 1 FROM public.current_profile() cp WHERE cp.user_role = 'network_admin'));

CREATE POLICY audit_logs_select_admin ON public.audit_logs
FOR SELECT TO authenticated
USING (EXISTS (SELECT 1 FROM public.current_profile() cp WHERE cp.user_role = 'network_admin'));

-- Deliberately no client INSERT/UPDATE/DELETE policies yet.
-- All stock-changing operations must go through validated backend services/RPCs.
-- Add narrowly-scoped write policies only after workflows and authorization are implemented.
