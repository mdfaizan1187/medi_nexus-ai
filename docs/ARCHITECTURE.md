# Architecture and data flows

## Components

- **Frontend:** React Router application with Supabase Auth session handling, a shared Axios client, and facility/medicine selectors on data-dependent pages.
- **Backend:** FastAPI route groups under `/api/v1`; dependencies resolve the current profile and route/service functions enforce role and facility scope.
- **Database:** Supabase PostgreSQL stores facility, medicine, batch, consumption, procurement, transfer, intelligence, transaction and audit records.
- **Engines:** deterministic statistical/rule-based modules calculate demand projections, expiry risk, inventory availability, reorder quantities, redistribution candidates and decision summaries.

## Trust boundaries

The browser receives only the Supabase publishable/anon key. The Supabase service-role key and demo token signing secret belong only in the backend environment. Since service-role access can bypass row-level security, API authorization must remain mandatory.

## Inventory consistency

`Repository.list` now pages through all matching records unless a caller explicitly supplies a finite `limit`. Inventory summaries and batch listings no longer stop at 500 batches. Reservation reads are also paginated and chunked.

Receipt uses `public.receive_inventory_batch`; adjustment uses `public.adjust_inventory_stock`. Each database function writes the inventory row and ledger/audit records in a single transaction. The adjustment function locks the batch and checks active, unexpired reservations before reducing available stock.

Any future reservation-creation function must lock the same inventory batch row before inserting an active reservation. Otherwise a concurrent reservation and adjustment could race. The current codebase does not expose a reservation-creation API route.

## API parameter dependencies

Facility-scoped forecasting, expiry, inventory, consumption, procurement and decision requests require `facility_id`. Forecasting, procurement and decision requests also require `medicine_id` as applicable. The frontend ResourcePage supplies these selectors and query parameters rather than calling those routes without context.

## Important workflow boundary

This release exposes operational data and recommendations. It does not claim that a full purchase-order approval/receipt lifecycle or transfer dispatch/receipt lifecycle is implemented end to end. Human approval and a verified ledger workflow are required before real-world stock movement.
