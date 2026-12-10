# Quickstart

Run the FastAPI backend and React frontend locally.

## Prerequisites

- Python 3.11+ and `pip install -r requirements.txt` (a virtual environment is recommended)
- Node.js and npm (see `frontend/package.json`)
- Snowflake credentials for a connected session. To connect to a real account, follow [LOCAL_SETUP.md](./LOCAL_SETUP.md).

## Run it

**Terminal 1: backend**
```bash
python -m src.api.main        # http://localhost:8000  (API docs at /docs, health at /health)
```

**Terminal 2: frontend**
```bash
cd frontend
npm install
npm run dev                   # http://localhost:5173
```

The frontend calls `http://localhost:8000` by default. To point it elsewhere, set `VITE_API_URL` in `frontend/.env.local`. The backend allows CORS from `localhost:3000` and `localhost:5173`.

Open http://localhost:5173 and complete the **Setup Wizard** on the Home page (connection check, database and schema creation, control tables, permission verification).

## Project layout

```
src/api/            FastAPI app (main.py) and v1 routers, one package per domain
src/domain/         Business logic
src/application/    Use cases and dependency injection
src/infrastructure/ Repositories, audit logging, database provider abstraction
frontend/src/       React pages, components, hooks, services, query keys
pages/, interlock.py  Original Streamlit UI (still used by the container image)
```

The API surface is large and changes often; treat http://localhost:8000/docs as the source of truth.

## Common commands

```bash
# Backend
pytest tests/

# Frontend (from frontend/)
npm run dev        # dev server
npm run build      # production build
npm run lint
npm test           # if configured; see package.json

# Legacy Streamlit UI
streamlit run interlock.py      # http://localhost:8501
```

## Troubleshooting

| Problem | Fix |
|---|---|
| Frontend can't reach API | Check `curl http://localhost:8000/health` and `VITE_API_URL` |
| Port 8000 / 5173 in use | `lsof -i :8000` (or `:5173`), then stop that process |
| Broken frontend install | `rm -rf node_modules package-lock.json && npm install` |
| Connection errors | See [LOCAL_SETUP.md](./LOCAL_SETUP.md) |
