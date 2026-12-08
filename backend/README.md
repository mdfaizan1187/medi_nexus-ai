# MediNexus AI — Backend

FastAPI backend package aligned to the deployed MediNexus AI schema:
`facilities`, `profiles`, `medicines`, `inventory_batches`, `daily_consumption`,
`suppliers`, `purchase_orders`, `purchase_order_items`, `transfer_proposals`,
`transfer_items`, `forecasts`, `expiry_alerts`, `recommendations`,
`simulation_runs`, `stock_transactions`, `inventory_reservations`, `audit_logs`.

## Important implementation status

This package is a consolidated, runnable backend foundation with API routes and
baseline deterministic intelligence functions. It is **not yet production-certified**.
The baseline forecasting method is not a trained Random Forest model, the
redistribution algorithm is a greedy baseline (not a cost-optimized OR-Tools
solution), and critical stock-changing transfer/consumption workflows must be
completed using database transactions/RPCs before live operational use.

The service-role Supabase client bypasses RLS. Every endpoint must enforce
authentication, role permissions, and facility access. Do not expose the service
key to the frontend. Review all network-wide read endpoints before production.

## Install

From this folder:

```powershell
python -m venv venv
.env\Scripts\Activate.ps1
pip install -r requirements.txt
Copy-Item .env.example .env
```

Fill `.env` with the Supabase Project URL, publishable/anon key, and secret/service
role key. Never commit `.env` or share the service key.

Run:

```powershell
uvicorn app.main:app --reload
```

Docs: http://127.0.0.1:8000/docs

## API groups

- `/health`, `/health/database`
- `/api/v1/auth`
- `/api/v1/facilities`
- `/api/v1/medicines`
- `/api/v1/inventory`
- `/api/v1/consumption`
- `/api/v1/suppliers`
- `/api/v1/forecasting`
- `/api/v1/expiry`
- `/api/v1/redistribution`
- `/api/v1/procurement`
- `/api/v1/decision`
- `/api/v1/simulations`
- `/api/v1/analytics`
- `/api/v1/alerts`

## Current roles

- `network_admin` — network-wide administration
- `facility_manager` — assigned facility management
- `inventory_officer` — assigned facility inventory
- `procurement_officer` — procurement role (supplier and PO write routes still to be added)

Non-network users must have a facility assignment. Network admins must have no facility assignment.

## Tests

```powershell
pytest -q
```

## Important next hardening work

1. Implement Supabase Auth profile provisioning/admin workflows.
2. Add explicit role checks to every write endpoint and facility-scoped list.
3. Implement inventory mutations using PostgreSQL RPC transactions with row locks.
4. Implement transfer proposal lifecycle: propose, approve, dispatch, receive, revalidate stock.
5. Deduplicate and schedule expiry alerts; do not create duplicates on every job run.
6. Implement full procurement PO lifecycle and incoming-stock accounting.
7. Train/evaluate forecasting models using chronological splits; persist forecasts.
8. Implement OR-Tools network optimization with distance, capacity, priority, shelf-life and transfer costs.
9. Make simulations snapshot-only and verify no live stock mutation.
10. Add API integration tests, RLS/security tests, rate limiting, monitoring and deployment config.

## Data integrity rules

- Never allow negative stock.
- Never transfer expired, reserved, or otherwise ineligible stock.
- Revalidate stock at approval and dispatch.
- Keep stock transaction history immutable.
- Prevent double allocation across proposals and reservations.
- Treat incoming procurement and transfers consistently in inventory position.
- Keep simulation runs separate from live inventory.
- Require human approval for physical transfers and procurement.
