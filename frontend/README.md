# Assistant frontend

Vue 3, TypeScript, Vite, Pinia, Vue Router, and Tailwind. Currently includes
session login, a responsive chat shell, and logout. The chat shell has an empty
conversation history and a draft composer; sending questions is not connected yet.

## Setup and run

Requires Node.js 20.19+ on the 20.x line, 22.13+ on the 22.x line, or 24+.

From this directory:

```powershell
npm ci
npm run dev
```

Start Django separately from `api` with its virtual environment and
`python manage.py runserver`. PostgreSQL must be running. Use an existing
Django account, or create one with `python manage.py createsuperuser`.
The local AI model is not required for login.

Open http://127.0.0.1:5173. Vite forwards `/api/` to Django on port 8000.
To change the backend address, copy `.env.example` to `.env` and edit
`API_PROXY_TARGET`. Never put passwords or secrets in frontend configuration.

## Checks and build

```powershell
npm run typecheck
npm run lint
npm run format:check
npm run build
```

The build writes static assets to `dist/`. Fonts and icons are local; the
browser does not need external CDNs. Production hosting must serve these files,
fall back to `index.html` for frontend routes, and forward `/api/` to Django on
the same origin. `npm run preview` previews built assets, but does not configure
production backend routing.

## Organization

- `features/auth`: authentication views, form, API service, store, and types.
- `features/chat`: chat view, sidebar, welcome screen, and draft composer.
- `components/ui`: shared presentation components.
- `services/http.ts`: JSON requests, cookies, CSRF, timeout, and API errors.
- `router`: navigation and session checks.
- `assets/styles`: local fonts and shared design tokens.

Design values come from the Stitch login `code.html` and the supplied
Warm Editorial Intelligence `DESIGN.md`. The login HTML takes precedence where
the exports disagree (notably radius names). No screenshot-derived measurements.
