# Snowflake Security - Quick Start Guide

Your full-stack application is ready! Here's how to get it running.

## Prerequisites

✅ **Already Installed:**
- Python 3.9+ (for backend)
- Node.js 26.5.0+ (for frontend) - just installed
- FastAPI backend with all dependencies
- React frontend with all dependencies

## Running the Application

### Option 1: Run Both Servers (Recommended)

**Terminal 1 - Start Backend API**
```bash
cd /Users/csealey/Git/interlock-database-governance
python -m src.api.main
```

📚 API docs at: http://localhost:8000/docs

**Terminal 2 - Start Frontend Dev Server**
```bash
cd /Users/csealey/Git/interlock-database-governance/frontend
npm run dev
```
✅ Frontend running at: http://localhost:5173

**Step 3 - Open in Browser**
```
http://localhost:5173
```

### Option 2: Just Backend (for API Testing)

```bash
cd /Users/csealey/Git/interlock-database-governance
python -m src.api.main
```

Access API docs at: http://localhost:8000/docs

## Project Structure

```
interlock-database-governance/
├── src/                          # Python backend
│   ├── api/
│   │   ├── v1/                  # One sub-package per domain: setup/, rbac/, rls/,
│   │   │   │                    # sod/, cls/, data_governance/, governance/,
│   │   │   │                    # health_checks/, integrations/, migration/,
│   │   │   │                    # monitoring/, settings/, templates/, user/
│   │   │   └── ...
│   │   └── main.py              # FastAPI app
│   ├── infrastructure/           # Database & services
│   ├── domain/                   # Business logic
│   └── application/              # Use cases
├── frontend/                     # React TypeScript app
│   ├── src/
│   │   ├── components/           # Layout components
│   │   ├── hooks/                # React Query hooks
│   │   ├── pages/                # Pages (Home, RBAC, Monitoring, ...)
│   │   └── api/                  # API client (client.ts, query-keys/)
│   ├── package.json
│   └── vite.config.ts            # Dev server config
└── requirements.txt              # Python dependencies
```

## Available Features

### Setup Wizard (Home Page)
- ✅ Real-time connection verification
- ✅ Database & schema creation
- ✅ Control tables setup
- ✅ Permission verification
- ✅ Progress tracking with 4-stage completion

### RBAC Orchestration
- ✅ Overview dashboard with metrics
- ✅ Role hierarchy visualization (data ready)
- ✅ Template catalog
- ✅ Reconciliation & drift analysis
- ✅ Health score tracking

## API Endpoints

The API has grown well beyond Setup and RBAC since this guide was first written — it now also covers RLS, SoD, CLS, data governance, health checks, integrations, migration, monitoring, settings, templates, and user management. The full, current list is always available at http://localhost:8000/docs (FastAPI's auto-generated Swagger UI); treat that as the source of truth rather than any hand-maintained list here.

## Troubleshooting

### Backend Issues
```bash
# Test API connection
curl http://localhost:8000/health

# View API documentation
# Open http://localhost:8000/docs in browser
```

### Frontend Issues
```bash
# Clear node_modules and reinstall
rm -rf node_modules package-lock.json
npm install

# Rebuild
npm run build

# Check dev server is running on port 5173
lsof -i :5173
```

### Port Already in Use
```bash
# Backend (port 8000)
lsof -i :8000  # Find process
kill -9 <PID>   # Kill process

# Frontend (port 5173)
lsof -i :5173
kill -9 <PID>
```

## Development Commands

### Backend
```bash
# Start API server
python -m src.api.main

# Run tests
pytest tests/

# View API docs
# http://localhost:8000/docs
```

### Frontend
```bash
# Install dependencies
npm install

# Start dev server
npm run dev

# Build for production
npm run build

# Preview production build
npm run preview

# Run linter
npm run lint
```

## Environment Setup

### Frontend Environment Variables
Create `frontend/.env.local`:
```env
VITE_API_URL=http://localhost:8000
```

## Next Steps

1. ✅ Start both servers
2. ✅ Complete the Setup Wizard
3. ✅ Explore RBAC features
4. ⬜ (Optional) Build custom components:
   - Role creation form
   - User offboarding wizard
   - Template deployment UI
   - Interactive role hierarchy graph

## Support

- Backend API docs: http://localhost:8000/docs
- Frontend code: See `frontend/README.md`
- Backend code: See project root

---

**Status: 🎉 Ready to run!**

Run both servers and visit http://localhost:5173 to get started.
