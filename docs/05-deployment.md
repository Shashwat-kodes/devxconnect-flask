# Deployment

The app is live at **https://devxconnect-flask.onrender.com**.

## Pieces involved

| Piece | What it does |
|---|---|
| **GitHub** ([Shashwat-kodes/devxconnect-flask](https://github.com/Shashwat-kodes/devxconnect-flask)) | Source of truth for the code. Render auto-deploys from the `main` branch on every push. |
| **Render** | Hosts the running Flask app as a free Web Service. Builds the app and runs it behind Gunicorn. |
| **Neon** | Hosts a free, persistent PostgreSQL database. The live app's `DATABASE_URL` points here. |
| **Gunicorn** | The production WSGI server that actually serves requests (replaces Flask's built-in dev server, which isn't meant for public traffic). |

## How a deploy happens

1. Code is pushed to `main` on GitHub
2. Render detects the push and runs the **Build Command**:
   `pip install -r requirements.txt`
3. Render starts the app with the **Start Command**: `gunicorn app:app`
4. The new version goes live, replacing the previous one

## Environment variables (set in Render's dashboard, not in code)

| Variable | Purpose |
|---|---|
| `SECRET_KEY` | Signs session cookies and CSRF tokens. Must be a long random string, never the local dev default. |
| `DATABASE_URL` | Neon's Postgres connection string. `config.py` automatically normalizes it (handles the legacy `postgres://` scheme and forces the `psycopg2` driver) so no manual editing is needed. |
| `PYTHON_VERSION` | Pins the Python version Render builds with. |

None of these live in the repository — they're configured directly in
Render's dashboard, which is the correct place for secrets (never commit a
real `SECRET_KEY` or database password to git).

## Local vs. production database

- **Locally**, with no `DATABASE_URL` set, the app falls back to a SQLite
  file (`devxconnect.db`) — see `config.py`.
- **In production**, `DATABASE_URL` is set to the Neon Postgres connection
  string. No code changes are needed to switch between them.

## First-time setup after a fresh deploy

Render's free tier has no shell/SSH access, so database tables were created
once from a local machine, pointed temporarily at the live database:

```bash
set DATABASE_URL=<neon-connection-string>
set FLASK_APP=app.py
flask init-db
```

This created empty tables. `flask seed` (which loads fake demo data) was
**deliberately not run** against production — the live site starts empty so
real users register their own accounts.

## Known free-tier limitations

- **Render free web service** sleeps after ~15 minutes of no traffic; the
  next visitor's first request can take 30-50 seconds while it wakes up.
- **Neon free database** similarly pauses when idle and auto-resumes on the
  next query, with a brief delay on the first request after being idle.
- Both are acceptable tradeoffs for a small-scale project; neither causes
  any data loss — they just add a short delay after a period of inactivity.
