
CREATE OR REPLACE FUNCTION public.receive_inventory_batch(
    p_facility_id uuid,
    p_medicine_id uuid,
    p_batch_number varchar,
    p_quantity numeric,
    p_expiry_date date,
    p_performed_by uuid,
    p_received_at timestamptz DEFAULT now(),
    p_unit_cost numeric DEFAULT NULL,
    p_storage_location varchar DEFAULT NULL,
    p_status varchar DEFAULT 'available',
    p_reason text DEFAULT 'Initial stock receipt'
)
RETURNS jsonb
LANGUAGE plpgsql
SECURITY INVOKER
SET search_path = public, pg_temp
AS $$
DECLARE
    v_batch public.inventory_batches%ROWTYPE;
    v_transaction public.stock_transactions%ROWTYPE;
BEGIN
    -- Validate receipt quantity.
    IF p_quantity IS NULL OR p_quantity <= 0 THEN
        RAISE EXCEPTION 'Receipt quantity must be greater than zero';
    END IF;

    IF p_quantity > 99999999999.999 THEN
        RAISE EXCEPTION 'Receipt quantity exceeds supported precision';
    END IF;

    IF p_batch_number IS NULL OR trim(p_batch_number) = '' THEN
        RAISE EXCEPTION 'Batch number is required';
    END IF;

    IF p_expiry_date IS NULL THEN
        RAISE EXCEPTION 'Expiry date is required';
    END IF;

    IF p_received_at IS NULL THEN
        RAISE EXCEPTION 'Received timestamp is required';
    END IF;

    IF p_unit_cost IS NOT NULL AND p_unit_cost < 0 THEN
        RAISE EXCEPTION 'Unit cost cannot be negative';
    END IF;

    -- Create the inventory batch.
    INSERT INTO public.inventory_batches (
        facility_id,
        medicine_id,
        batch_number,
        quantity_received,
        quantity_available,
        expiry_date,
        received_at,
        unit_cost,
        storage_location,
        status
    )
    VALUES (
        p_facility_id,
        p_medicine_id,
        trim(p_batch_number),
        p_quantity,
        p_quantity,
        p_expiry_date,
        p_received_at,
        p_unit_cost,
        p_storage_location,
        p_status
    )
    RETURNING * INTO v_batch;

    -- Record the initial stock receipt.
    INSERT INTO public.stock_transactions (
        facility_id,
        medicine_id,
        batch_id,
        transaction_type,
        quantity,
        reason,
        performed_by
    )
    VALUES (
        v_batch.facility_id,
        v_batch.medicine_id,
        v_batch.id,
        'receipt',
        p_quantity,
        p_reason,
        p_performed_by
    )
    RETURNING * INTO v_transaction;

    -- Return both records.
    RETURN jsonb_build_object(
        'batch', to_jsonb(v_batch),
        'transaction', to_jsonb(v_transaction)
    );
END;
$$;

-- Restrict RPC execution to the backend service role.
REVOKE ALL ON FUNCTION public.receive_inventory_batch(
    uuid, uuid, varchar, numeric, date, uuid,
    timestamptz, numeric, varchar, varchar, text
) FROM PUBLIC, anon, authenticated;

GRANT EXECUTE ON FUNCTION public.receive_inventory_batch(
    uuid, uuid, varchar, numeric, date, uuid,
    timestamptz, numeric, varchar, varchar, text
) TO service_role;
