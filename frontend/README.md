# CortexFlow — Frontend

Dependency-free HTML/CSS/JavaScript single-page app for the
[Enterprise AI Platform](../README.md). No npm, no build step: serve it with
any static server and it talks directly to the FastAPI backend.

## Run it

1. Start the backend first (see the [main README](../README.md#quick-start)) —
   it should be listening on `http://127.0.0.1:8000`.
2. Serve this folder:

   ```bash
   cd frontend
   python -m http.server 5500
   ```

3. Open <http://127.0.0.1:5500>. If your backend runs elsewhere, click the
   **API: …** link on the login screen to change the base URL (stored in
   `localStorage`).

## First account

Sign-up is invite-only: choose **Request access** and enter the
`SIGNUP_SECRET` from `backend/.env`. Make the first account **admin** to
unlock user management.

## Pages

| Route | Roles | Backend endpoints |
|---|---|---|
| `#/dashboard` | admin, manager | `GET /dashboard/stats` |
| `#/workflows` | everyone | `GET/POST/PUT/DELETE /workflows` |
| `#/decisions` | admin, manager | `POST /decisions/evaluate`, `GET /decisions/history` |
| `#/mining` | admin, manager | `GET /process-mining/summary` |
| `#/agents` | everyone | `POST /agents/compliance`, `/approval`, `/document` |
| `#/predict` | everyone | `POST /ai/predict` |
| `#/copilot` | everyone | `POST /copilot/ask` |
| `#/users` | admin | `GET /users`, `PUT /users/{id}/role` |

UI role gating mirrors the backend's permission dependencies; the backend
remains the enforcement point. The JWT is decoded client-side only to read
username/role for display — the backend verifies it on every request.

## Design notes

- Enterprise dark design system in `css/style.css`: indigo→cyan gradient
  accents, glass cards, staggered page entrances, animated counters and
  outcome bars, skeleton loading shimmer, copilot typing indicator.
- Fully responsive with off-canvas mobile navigation, visible focus states,
  and `prefers-reduced-motion` support.
- Per-page photographic backgrounds are toned down with overlays so content
  stays readable; asset paths are relative, so the SPA also works when
  served from a sub-path.
