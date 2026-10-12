# Marko frontend

Run from `frontend`:

```powershell
npm ci
npm run dev
```

The development server proxies `/api/` to `http://127.0.0.1:8000`. Override it
with `API_PROXY_TARGET` in `frontend/.env` when needed. Frontend environment
variables must not contain secrets.

Production building and serving are handled by the frontend Docker image.
