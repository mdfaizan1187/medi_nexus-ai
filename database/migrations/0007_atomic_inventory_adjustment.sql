-- MediNexus AI | Migration 0007: atomic, reservation-aware stock adjustments
-- Apply to the MediNexus project only. This migration is additive.
CREATE OR REPLACE FUNCTION public.adjust_inventory_stock(
    p_batch_id uuid,
    p_facility_id uuid,
    p_adjustment_type varchar,
    p_quantity numeric,
    p_performed_by uuid,
    p_reason text
)
RETURNS jsonb
LANGUAGE plpgsql
SECURITY INVOKER
SET search_path = public, pg_temp
AS $$
DECLARE
    v_batch public.inventory_batches%ROWTYPE;
    v_transaction public.stock_transactions%ROWTYPE;
    v_audit public.audit_logs%ROWTYPE;
    v_reserved numeric(14,3);
    v_before jsonb;
    v_new_quantity numeric(14,3);
BEGIN
    IF p_adjustment_type NOT IN ('adjustment_in', 'adjustment_out') THEN
        RAISE EXCEPTION 'Unsupported adjustment type';
    END IF;
    IF p_quantity IS NULL OR p_quantity <= 0 THEN
        RAISE EXCEPTION 'Adjustment quantity must be greater than zero';
    END IF;
    IF p_quantity > 99999999999.999 OR p_quantity <> trunc(p_quantity, 3) THEN
        RAISE EXCEPTION 'Adjustment quantity exceeds supported precision';
    END IF;
    IF p_reason IS NULL OR length(trim(p_reason)) = 0 THEN
        RAISE EXCEPTION 'Adjustment reason is required';
    END IF;

    -- All stock-changing routines must lock this row before touching
    -- reservations; reservation creation must follow the same lock order.
    SELECT * INTO v_batch
    FROM public.inventory_batches
    WHERE id = p_batch_id AND facility_id = p_facility_id
    FOR UPDATE;

    IF NOT FOUND THEN
        RAISE EXCEPTION 'Inventory batch not found for this facility';
    END IF;
    IF v_batch.status IN ('quarantined', 'recalled') THEN
        RAISE EXCEPTION 'Cannot adjust quarantined or recalled stock';
    END IF;

    SELECT COALESCE(SUM(r.quantity), 0)
    INTO v_reserved
    FROM public.inventory_reservations r
    WHERE r.batch_id = p_batch_id
      AND r.status = 'active'
      AND (r.expires_at IS NULL OR r.expires_at > now());

    v_before := to_jsonb(v_batch);

    IF p_adjustment_type = 'adjustment_out' THEN
        IF v_batch.quantity_available - p_quantity < v_reserved THEN
            RAISE EXCEPTION 'Adjustment would reduce stock below active reservations';
        END IF;
        v_new_quantity := v_batch.quantity_available - p_quantity;
    ELSE
        IF v_batch.expiry_date < CURRENT_DATE THEN
            RAISE EXCEPTION 'Cannot add stock to an expired batch';
        END IF;
        v_new_quantity := v_batch.quantity_available + p_quantity;
        IF v_new_quantity > v_batch.quantity_received THEN
            RAISE EXCEPTION 'Adjustment would exceed received batch quantity';
        END IF;
    END IF;

    UPDATE public.inventory_batches
    SET quantity_available = v_new_quantity,
        status = CASE
            WHEN v_new_quantity = 0 THEN 'depleted'
            WHEN status = 'depleted' THEN 'available'
            ELSE status
        END
    WHERE id = p_batch_id
    RETURNING * INTO v_batch;

    INSERT INTO public.stock_transactions (
        facility_id, medicine_id, batch_id, transaction_type,
        quantity, reason, performed_by
    ) VALUES (
        v_batch.facility_id, v_batch.medicine_id, v_batch.id,
        p_adjustment_type, p_quantity, trim(p_reason), p_performed_by
    ) RETURNING * INTO v_transaction;

    INSERT INTO public.audit_logs (
        actor_profile_id, action, entity_type, entity_id,
        before_data, after_data, reason
    ) VALUES (
        p_performed_by, 'inventory.stock_adjusted', 'inventory_batch',
        v_batch.id, v_before, to_jsonb(v_batch), trim(p_reason)
    ) RETURNING * INTO v_audit;

    RETURN jsonb_build_object(
        'batch', to_jsonb(v_batch),
        'transaction', to_jsonb(v_transaction),
        'audit', to_jsonb(v_audit)
    );
END;
$$;

REVOKE ALL ON FUNCTION public.adjust_inventory_stock(
    uuid, uuid, varchar, numeric, uuid, text
) FROM PUBLIC, anon, authenticated;

GRANT EXECUTE ON FUNCTION public.adjust_inventory_stock(
    uuid, uuid, varchar, numeric, uuid, text
) TO service_role;
