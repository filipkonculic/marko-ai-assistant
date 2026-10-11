# Assistant frontend

## Requirements

- Node.js 20.19+, 22.13+, or 24+
- Running backend API

## Setup

Run commands from the `frontend` directory and install locked dependencies:

```powershell
npm ci
```

The development server forwards `/api/` to `http://127.0.0.1:8000` by default.
To use another backend address, copy the environment template and change
`API_PROXY_TARGET`:

```powershell
Copy-Item .env.example .env
```

Do not place secrets in frontend environment variables.

Start the development server:

```powershell
npm run dev
```

Create and preview a production build when needed:

```powershell
npm run build
npm run preview
```
