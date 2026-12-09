# MediNexus AI — Frontend

React + TypeScript + Vite healthcare supply-chain intelligence interface.

## Setup
1. Extract this folder into `C:\Document\Medi_nexus-ai\frontend` (or replace the existing frontend after backing it up).
2. Copy `.env.example` to `.env` and fill in your Supabase **publishable/anon** key and project URL. Never put a service-role key in the frontend.
3. Confirm the backend is running at `http://127.0.0.1:8000`.
4. In PowerShell, from the frontend directory:

```powershell
npm install
npm run dev
```

Open the Vite URL shown in the terminal (normally `http://localhost:5173`).

## Backend integration
The API client sends Supabase access tokens as `Authorization: Bearer ...` and uses `VITE_API_BASE_URL`.
The UI is organized into dashboard, facilities, medicines, inventory, consumption, forecasting, expiry, redistribution, procurement, decision, simulations, analytics, alerts and audit views.

**Important:** the backend package previously discussed is a starter API foundation, not a production-certified system. Endpoint response shapes and some route paths may differ from this UI's adapters. All API paths are centralized in `src/api/endpoints.ts`; adjust there to match the live OpenAPI document at `http://127.0.0.1:8000/docs`. Pages show clear loading/error/empty states and do not silently fabricate live inventory data. The overview uses explicitly-labelled illustrative trend data only where noted.

## Security
- Only the Supabase publishable/anon key belongs in the browser.
- Never expose `SUPABASE_SERVICE_ROLE_KEY`.
- Authorization must be enforced by FastAPI; hiding navigation is not security.
- Inventory mutations must use backend transactional endpoints with ledger updates and revalidation.


## Guest Demo Mode

The login page includes **Explore Demo**. It requests a short-lived guest token
from the backend and stores it in the current browser tab's `sessionStorage`.
The guest role is `demo_viewer`; it is not a staff role and does not use a
Supabase account. The sidebar displays **DEMO MODE · READ ONLY**.

Demo access requires the backend settings documented in `backend/README.md`.
Supplier and alert pages are hidden for guests, and the backend independently
rejects guest requests to endpoints outside the demo read allowlist.
