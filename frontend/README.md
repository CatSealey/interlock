# InterLock - Frontend

React + TypeScript frontend for InterLock data-platform governance and RBAC orchestration (Snowflake first, other platforms planned), built with Vite.

## Tech Stack

- **React 18** - UI library
- **TypeScript** - Type safety
- **Vite** - Build tool and dev server
- **TanStack Query** - Server state management
- **React Router** - Client-side routing
- **Tailwind CSS** - Styling
- **Axios** - HTTP client

## Getting Started

### Prerequisites

- Node.js 18+ 
- npm or yarn

### Installation

```bash
npm install
```

### Development

```bash
npm run dev
```

The app will be available at `http://localhost:5173`

The dev server proxies `/api` requests to `http://localhost:8000` (FastAPI backend).

### Build

```bash
npm run build
```

Produces optimized production bundle in `dist/` directory.

### Preview

```bash
npm run preview
```

Preview production build locally.

## Project Structure

```
frontend/
├── src/
│   ├── components/
│   │   └── Layout.tsx       # Main layout with sidebar
│   ├── hooks/
│   │   ├── useSetup.ts      # Setup wizard queries/mutations
│   │   └── useRBAC.ts       # RBAC orchestration queries/mutations
│   ├── lib/
│   │   └── api.ts           # API client and types
│   ├── pages/
│   │   ├── Home.tsx         # Setup wizard page
│   │   └── RBAC.tsx         # RBAC orchestration page
│   ├── App.tsx              # Main app with routing
│   ├── main.tsx             # Entry point
│   └── index.css            # Global styles
├── index.html
├── package.json
├── tsconfig.json
├── vite.config.ts
└── tailwind.config.js
```

## API Integration

### Setup Endpoints

- `GET /api/v1/setup/status` - Check setup progress
- `POST /api/v1/setup/stage-2/database` - Create DB & schema
- `POST /api/v1/setup/stage-3/control-tables` - Create tables
- `POST /api/v1/setup/permissions/verify` - Verify permissions

### RBAC Endpoints

- `POST /api/v1/rbac/roles` - Create roles
- `POST /api/v1/rbac/roles/grant` - Grant roles
- `POST /api/v1/rbac/users/offboard` - Offboard users
- `POST /api/v1/rbac/templates/deploy` - Deploy templates
- `GET /api/v1/rbac/roles/hierarchy` - Role hierarchy
- `GET /api/v1/rbac/reconciliation/drift` - Drift analysis
- `GET /api/v1/rbac/templates` - Available templates

## Features

### Home Page (Setup Wizard)
- Real-time setup progress tracking
- 4-stage initialization wizard
- Status indicators and action buttons
- Completion tracking

### RBAC Orchestration
- **Overview**: Key metrics and health scores
- **Role Hierarchy**: Interactive role tree visualization
- **Templates**: Available RBAC templates
- **Reconciliation**: Drift detection and analysis

## Styling

Uses **Tailwind CSS** with custom utilities in `src/index.css`:
- `.btn-primary`, `.btn-secondary`, `.btn-danger` - Button styles
- `.card` - Card component style

## Environment Variables

Create `.env.local` from `.env.example`:

```env
VITE_API_URL=http://localhost:8000
```

## Development Notes

- TanStack Query handles caching and synchronization with the backend
- Mutations automatically invalidate affected queries
- Real-time status polling with configurable intervals
- Type-safe API layer with full TypeScript support

## Next Steps

1. Run backend FastAPI server: `python -m src.api.main`
2. Run frontend dev server: `npm run dev`
3. Open http://localhost:5173
4. Complete setup wizard
5. Explore RBAC orchestration features
