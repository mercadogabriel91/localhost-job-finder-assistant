# Frontend (job-swipe)

Vite + React + TypeScript shell with Swipe / Applied routes and a typed API client.

## Scripts

| Script | Purpose |
|--------|---------|
| `npm run dev` | Vite dev server (`0.0.0.0:5173` in Docker) |
| `npm run typecheck` | `tsc -b` |
| `npm run build` | Typecheck + production bundle |
| `npm run preview` | Preview production build |

## Env

- `VITE_API_BASE_URL` — FastAPI origin (default `http://localhost:8000`). Browser calls the host-published API port, not the compose service name.

## Docker

```bash
docker compose up --build web
```

App: http://localhost:5173 (or `WEB_PORT`).
