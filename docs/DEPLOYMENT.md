# Deploying the Tangent backend on Render

The repo contains `render.yaml`, a Render Blueprint that creates the backend web service and a PostgreSQL database in one go.

## First time

1. Sign in at https://dashboard.render.com with GitHub.
2. Click **New** then **Blueprint**.
3. Pick the `Tangent` repository and click **Connect**.
4. Render shows the two resources it will create: `tangent-backend` (web service) and `tangent-db` (PostgreSQL). Click **Apply**.
5. Wait until `tangent-backend` shows **Live** (the first build takes a few minutes).
6. Open the service and copy its URL, for example `https://tangent-backend-xxxx.onrender.com`.
7. Check it in any browser: `https://tangent-backend-xxxx.onrender.com/health` should show `{"status":"ok"}`.

## After that

- Every push to `main` redeploys automatically.
- Logs are under the service's **Logs** tab.
- The phone app points at the URL through `EXPO_PUBLIC_API_URL` in `frontend/.env`.

## Things to know about the free plan

- The service sleeps after 15 minutes without requests. The first request after that takes up to a minute while it wakes up. Open `/health` in a browser a minute before a demo.
- The free PostgreSQL database expires after 30 days. Before the final demo, either upgrade it or create a new one from the same Blueprint.
