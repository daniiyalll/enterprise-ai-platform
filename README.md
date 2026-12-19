<div align="center">

# CortexFlow

### Enterprise Autonomous Business Process Intelligence Platform

**Workflow intelligence, decided by AI** — a rules + ML decision engine, specialist
AI agents, risk prediction, a conversational copilot and process mining,
unified in one auditable platform.

**Live demo:** _coming soon — link will be added after deployment._

![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?logo=python&logoColor=white)
![FastAPI](https://img.shields.io/badge/FastAPI-0.140-009688?logo=fastapi&logoColor=white)
![PostgreSQL](https://img.shields.io/badge/PostgreSQL-SQLAlchemy%202-4169E1?logo=postgresql&logoColor=white)
![Frontend](https://img.shields.io/badge/Frontend-Vanilla%20JS%20SPA-F7DF1E?logo=javascript&logoColor=black)
![Auth](https://img.shields.io/badge/Auth-JWT%20%2B%20RBAC-6366F1)
![Tests](https://img.shields.io/badge/Tests-pytest%20(9%20passing)-22c55e)

</div>

![CortexFlow login](docs/screenshots/login.png)

## Overview

CortexFlow was built during the **Ezitech internship** to answer a practical
enterprise question: *can routine business approvals be decided automatically,
explainably, and safely?* Every case is evaluated by three specialist agents
(Approval, Compliance, Document), combined by a decision engine that reports a
final outcome with a confidence score and a human-readable explanation, and
recorded in a full audit trail. Around that core sit workflow management, an
ML risk-prediction model, a plain-language copilot, and process mining over
workflow event logs.

## Screenshots

| Dashboard | Copilot |
|---|---|
| ![Dashboard](docs/screenshots/dashboard.png) | ![Copilot](docs/screenshots/copilot-answer.png) |

| Workflows | Login (mobile) |
|---|---|
| ![Workflows](docs/screenshots/workflows.png) | ![Mobile login](docs/screenshots/login-mobile.png) |

## Key features

| Area | What it does |
|---|---|
| **Decision engine** | Combines agent verdicts into approve / reject / review-required with confidence scoring and explanations (`POST /decisions/evaluate`) |
| **AI agents** | Approval, Compliance and Document agents, each callable individually |
| **Risk prediction** | scikit-learn model scoring workflow risk from duration, approvals and priority |
| **Copilot** | Plain-language Q&A over a case, routing to the right agents and explaining the outcome |
| **Process mining** | pm4py analysis of event logs: discovery, bottlenecks, performance, frequent paths |
| **Workflows** | Full CRUD with status lifecycle and role-based write/delete permissions |
| **Dashboard** | Live totals, approval/rejection/review breakdown, average confidence, compliance & document failure counts |
| **Auth & RBAC** | JWT (OAuth2 password flow), bcrypt password hashing, admin/manager/employee roles, invite-only sign-up |
| **Audit trail** | Middleware logs every API request with user, method, endpoint and status code |
| **Frontend** | Dependency-free SPA: animated enterprise UI, per-page themes, mobile off-canvas navigation, reduced-motion support |

## Architecture

```mermaid
flowchart LR
    subgraph Client
        UI["CortexFlow SPA<br/>HTML · CSS · Vanilla JS"]
    end
    subgraph Backend["FastAPI backend (/api/v1)"]
        AUTH["Auth + RBAC<br/>JWT"]
        DEC["Decision engine"]
        AGENTS["AI agents<br/>Approval · Compliance · Document"]
        ML["Risk model<br/>scikit-learn"]
        COP["Copilot"]
        PM["Process mining<br/>pm4py"]
        AUDIT["Audit middleware"]
    end
    DB[("PostgreSQL<br/>SQLAlchemy + Alembic")]
    UI -->|Bearer token| AUTH
    UI --> DEC & COP & PM
    DEC --> AGENTS
    COP --> AGENTS
    DEC --> ML
    AUTH & DEC & PM --> DB
    AUDIT --> DB
```

## Tech stack

| Layer | Technology |
|---|---|
| Backend | Python, FastAPI, SQLAlchemy 2, Alembic, Pydantic |
| Database | PostgreSQL (SQLite only for the isolated test suite) |
| AI / ML | scikit-learn, pandas, pm4py, joblib |
| Auth | JWT via python-jose, bcrypt via passlib |
| Frontend | HTML5, CSS3, vanilla JavaScript — no build step |

## Quick start

### Prerequisites

- Python 3.10+
- PostgreSQL running locally (or any reachable instance)

### 1. Backend

**Windows (PowerShell)**

```powershell
cd backend
py -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
Copy-Item .env.example .env   # then edit .env with your values
alembic upgrade head
uvicorn app.main:app --reload
```

**macOS / Linux**

```bash
cd backend
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env          # then edit .env with your values
alembic upgrade head
uvicorn app.main:app --reload
```

Backend: <http://127.0.0.1:8000> · Interactive API docs: <http://127.0.0.1:8000/docs>

### 2. Frontend

```bash
cd frontend
python -m http.server 5500
```

Open <http://127.0.0.1:5500>. If your backend runs elsewhere, change the API
base from the login screen (stored in `localStorage`, no rebuild needed).

### 3. First account

Sign-up is invite-only: use **Request access** on the login screen and enter
the `SIGNUP_SECRET` from `backend/.env`. Make the first account role **admin**
so you can manage other users from the Users page.

## Environment variables

Copy `backend/.env.example` to `backend/.env` and fill in your own values:

| Variable | Description |
|---|---|
| `DATABASE_URL` | PostgreSQL connection string, e.g. `postgresql://postgres:yourpassword@localhost:5432/enterprise_ai_platform` |
| `SECRET_KEY` | Long random string used to sign JWT auth tokens |
| `SIGNUP_SECRET` | Invite code required to create new accounts |
| `DEMO_PASSWORD` | Optional: enables seeded demo admin + sample data (live demo) |

## API at a glance

Base path: `/api/v1` — full interactive documentation at `/docs`.

| Endpoint | Purpose |
|---|---|
| `POST /auth/signup`, `POST /auth/login` | Invite-only registration, JWT login |
| `GET/POST /workflows/`, `PUT/DELETE /workflows/{id}` | Workflow management |
| `POST /decisions/evaluate`, `GET /decisions/history` | Decision engine + history |
| `POST /agents/compliance` · `/approval` · `/document` | Individual AI agents |
| `POST /ai/predict` | ML risk prediction |
| `POST /copilot/ask` | Conversational copilot |
| `GET /process-mining/summary` (+ `discover`, `bottlenecks`, `performance`, `frequent-paths`) | Process mining |
| `GET /dashboard/stats` | Dashboard aggregates |
| `GET /users/`, `PUT /users/{id}/role` | Admin user management |

## Project structure

```
enterprise-ai-platform/
├── backend/
│   ├── app/
│   │   ├── api/          # route handlers (auth, workflows, decisions, agents, ...)
│   │   ├── agents/       # approval / compliance / document agents
│   │   ├── ai/           # risk-prediction model
│   │   ├── core/         # config, security, roles & permissions
│   │   ├── database/     # engine, session, declarative base
│   │   ├── models/       # SQLAlchemy models
│   │   ├── schemas/      # Pydantic request/response schemas
│   │   └── services/     # decision engine, copilot, process mining, ...
│   ├── alembic/          # database migrations
│   ├── dataset/          # training data + workflow event log
│   ├── tests/            # pytest suite (isolated throwaway DB)
│   └── .env.example      # environment template (copy to .env)
├── frontend/
│   ├── index.html        # SPA entry point
│   ├── css/style.css     # enterprise design system + animations
│   └── js/               # router, API client, UI shell, page modules
└── docs/screenshots/     # README screenshots
```

## Deploy on Vercel (free) — live demo

The repo is ready for a single Vercel project serving the frontend and the
FastAPI backend together (`api/index.py` + `vercel.json` rewrites; the
frontend calls the API same-origin at `/api/v1`).

1. **Database:** create a free PostgreSQL database at
   [neon.tech](https://neon.tech) (use a separate Neon project/database from
   any other app) and copy its connection string.
2. **Vercel:** sign up at [vercel.com](https://vercel.com) with GitHub →
   **Add New → Project** → import `daniiyalll/enterprise-ai-platform`.
   Leave the root directory as the repo root; no build command is needed.
3. **Environment variables** (Production):

   | Variable | Value |
   |---|---|
   | `DATABASE_URL` | Neon connection string, pasted as-is (`postgresql://...?sslmode=require`) |
| `DB_SCHEMA` | `cortexflow` — dedicated schema in the shared Neon database (created automatically; keeps CortexFlow tables separate from other apps) |
   | `SECRET_KEY` | Long random string (JWT signing) |
   | `SIGNUP_SECRET` | Invite code for new sign-ups |
   | `DEMO_PASSWORD` | Password for the seeded demo account (see below) |
   | `DEMO_USERNAME` | Optional, defaults to `demo` |
   | `DEMO_EMAIL` | Optional, defaults to `demo@cortexflow.example` |

4. **Deploy.** Tables are created automatically on first request. Check
   `https://<your-project>.vercel.app/api/v1/health/health`.

**Demo login:** when `DEMO_PASSWORD` is set, an admin demo account
(`DEMO_USERNAME` / `DEMO_PASSWORD`) plus sample workflows and decisions are
seeded idempotently, so the dashboard is populated for visitors. Share those
credentials only where you want demo access; remove `DEMO_PASSWORD` and
redeploy to disable seeding (the account itself remains until deleted).

Notes: free-tier cold starts add a few seconds to the first request. The
risk model retrains in memory if the bundled pickle's scikit-learn version
doesn't match the runtime. Process mining is implemented with the Python standard library
(same output shape as the original pm4py version), keeping the
serverless function small.

## Testing

```bash
cd backend
pip install pytest httpx
pytest
```

The suite (auth, health, workflow permissions) runs against an isolated
throwaway database and never touches your real PostgreSQL data.

## Security notes

- **Never commit `.env`.** Secrets live only in `backend/.env`, which is
  git-ignored; `backend/.env.example` contains placeholders only.
- A real `.env` was committed earlier in this repository's history. It has
  been removed from the working tree, but **history was not rewritten** — any
  secrets it contained should be considered exposed and **rotated**
  (`SECRET_KEY`, `SIGNUP_SECRET`, and the database password).
- CORS currently allows all origins for local development (auth uses a Bearer
  header, not cookies). Lock `allow_origins` in `backend/app/main.py` down to
  your real frontend origin before deploying.
- The frontend decodes the JWT client-side only to read username/role for
  display and navigation; the backend verifies the token on every request.

## Roadmap

- [ ] Docker Compose one-command setup (backend + frontend + PostgreSQL)
- [ ] CI pipeline running the pytest suite on every push
- [ ] Charts for process-mining bottlenecks and decision trends
- [ ] Refresh-token flow and password reset
- [ ] Role-scoped dashboard for employees

## Author

Built by **Daniyal** ([@daniiyalll](https://github.com/daniiyalll)) during the
Ezitech internship.
