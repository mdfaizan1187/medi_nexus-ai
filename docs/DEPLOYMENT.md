# Deployment checklist

## Render (FastAPI)

- Root directory: `backend`
- Build/install command: `pip install -r requirements.txt`
- Start command: `uvicorn app.main:app --host 0.0.0.0 --port $PORT`
- Configure backend environment variables from `backend/.env.example`.
- Set `CORS_ORIGINS` to the exact deployed Vercel origin(s), comma-separated.
- Keep `SUPABASE_SERVICE_ROLE_KEY` and `DEMO_TOKEN_SECRET` in Render secrets only.
- Configure `DEMO_MODE_ENABLED=True` only when the guest experience is desired.
- Health check: `/health` (database health endpoint requires database credentials/connectivity).

## Vercel (React/Vite)

- Root directory: `frontend`
- Build command: `npm run build`
- Output directory: `dist`
- Environment variables:
  - `VITE_API_BASE_URL=https://YOUR_RENDER_SERVICE.onrender.com/api/v1`
  - `VITE_SUPABASE_URL=https://YOUR_PROJECT_REF.supabase.co`
  - `VITE_SUPABASE_ANON_KEY=YOUR_PUBLISHABLE_OR_ANON_KEY`
- Do not add the service-role key or demo token secret to Vercel.

## Production verification

1. Open the Vercel deployment in a private/incognito browser and confirm it is not blocked by deployment protection.
2. Check the Render `/health` endpoint and API `/docs`.
3. Confirm CORS allows the deployed frontend origin.
4. Confirm login works with a test user and profile role/facility assignment.
5. Confirm the guest demo session can be issued and read-only requests work.
6. Confirm a demo POST to `/api/v1/inventory/adjustments` is rejected with 403.
7. Verify required SQL functions exist in the MediNexus database; never assume that local migration files were applied remotely. Before using Supabase CLI on an existing linked project, compare local and remote migration history (`supabase migration list`) because the receipt RPC may have been applied under an earlier legacy version.
8. Use a dedicated test facility/database for stock mutation tests.
9. Check Render and Vercel logs for startup/build errors without exposing secrets.

## Environment variables

Backend template: `backend/.env.example`  
Frontend template: `frontend/.env.example`

Copy the templates locally and replace placeholders using your deployment provider's secret manager. Never commit `.env` files.
