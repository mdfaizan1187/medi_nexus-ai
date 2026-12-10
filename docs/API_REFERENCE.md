# API reference

The running FastAPI service publishes the complete OpenAPI document at `/docs` and `/openapi.json`. All application endpoints below are prefixed with `/api/v1`; the health endpoints are mounted at the root.

| Group | Route | Method | Required inputs |
|---|---|---:|---|
| Auth | `/auth/me` | GET | Bearer access token |
| Demo | `/demo/session` | POST | Demo mode enabled on backend |
| Facilities | `/facilities` | GET | Authenticated profile |
| Medicines | `/medicines` | GET | Authenticated profile |
| Suppliers | `/suppliers` | GET | Authenticated profile |
| Inventory | `/inventory/batches` | GET | `facility_id`; optional `medicine_id` |
| Inventory | `/inventory/summary` | GET | `facility_id` |
| Inventory | `/inventory/batches` | POST | Batch receipt schema; authorized inventory role |
| Inventory | `/inventory/adjustments` | POST | Batch/facility/type/quantity/reason; authorized inventory role |
| Consumption | `/consumption` | GET/POST | See OpenAPI schema; facility-scoped |
| Forecasting | `/forecasting/predict` | GET | `facility_id`, `medicine_id`; optional `horizon_days` |
| Forecasting | `/forecasting/metrics` | GET | `facility_id`, `medicine_id`; optional `lead_days` |
| Expiry | `/expiry/assess` | GET | `facility_id` |
| Redistribution | `/redistribution/network-stock` | GET | Role-scoped network/facility stock |
| Procurement | `/procurement/recommendation` | GET | `facility_id`, `medicine_id`; optional `lead_days` |
| Decisions | `/decision/facility` | GET | `facility_id`, `medicine_id` |
| Simulations | `/simulations` | POST | Scenario payload; demo requests are non-persistent |
| Analytics | `/analytics/facility` | GET | `facility_id` |
| Analytics | `/analytics/network` | GET | Network admin or demo viewer |
| Alerts | `/alerts/expiry` | GET | Network admin or facility-scoped profile |

## Authentication

Staff requests use `Authorization: Bearer <Supabase access token>`. The backend maps the authenticated user to an active profile and checks role and facility scope.

Guest demo requests use the token returned by `POST /api/v1/demo/session`. Demo tokens are backend-signed and expire according to `DEMO_TOKEN_TTL_SECONDS`. Demo access is restricted by middleware to the explicit read allowlist and the non-persistent simulation endpoint; all other mutations return HTTP 403.

## Important status codes

- `401` — missing, invalid or expired authentication.
- `403` — role/facility restriction or demo-mode write restriction.
- `404` — requested record/history not found.
- `422` — request validation or business-rule violation.
- `503` — backend dependency unavailable.

The OpenAPI schema is authoritative for exact request/response fields and validation constraints.
