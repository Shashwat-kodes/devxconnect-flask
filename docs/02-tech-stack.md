# Tech Stack

## Backend

| Technology | Version | Purpose |
|---|---|---|
| Python | 3.13 | Core language |
| Flask | 3.0.3 | Web framework — routing, request handling |
| Flask-SQLAlchemy | 3.1.1 | ORM — maps Python classes to database tables |
| Flask-Login | 0.6.3 | Session-based authentication |
| Flask-WTF | 1.2.1 | Form handling + CSRF protection |
| Werkzeug | 3.0.4 | WSGI toolkit Flask is built on; password hashing (PBKDF2) |
| python-dotenv | 1.0.1 | Loads environment variables from a `.env` file locally |
| Gunicorn | 27.0.1 | Production WSGI server |
| psycopg2-binary | 2.9.13 | PostgreSQL driver used by SQLAlchemy |

## Database

- **Local development:** SQLite (`devxconnect.db`), a single file, zero setup
- **Production:** PostgreSQL, hosted free on [Neon](https://neon.tech)
- Switching between them requires **no code change** — the app reads a
  `DATABASE_URL` environment variable (see `config.py`); if it's unset, it
  falls back to the local SQLite file

## Frontend

- **Jinja2** — Flask's built-in server-side templating engine. Every page is
  rendered as HTML on the server and sent to the browser — there is no
  separate JavaScript frontend framework (no React/Vue/Angular). This is a
  classic multi-page server-rendered application.
- **Hand-written CSS** (`static/css/style.css`) — a custom glassmorphism
  design system, no Bootstrap/Tailwind.

## Why these choices

- **Flask over Django**: the app is small enough to benefit from Flask's
  minimal, unopinionated structure rather than Django's heavier built-in
  conventions (admin panel, ORM migrations framework, etc. that this project
  doesn't need).
- **Flask over FastAPI**: FastAPI is built around returning JSON from async
  routes, which matters for APIs consumed by a separate frontend. This app
  serves full HTML pages directly, which is Flask's core strength via Jinja2.
- **Session auth (Flask-Login) over JWT**: this app has one server rendering
  pages to a browser, not a separate API serving multiple different client
  types. Session cookies are HttpOnly (JavaScript can't read them, which
  protects against XSS token theft) and are trivially revocable on logout —
  both weaker guarantees with a typical client-stored JWT.
- **SQLite for development, Postgres for production**: SQLite needs no
  running server process and is instantly portable (a single file), ideal
  for local development. Postgres handles real concurrent multi-user writes,
  which the live deployment needs and SQLite is not designed for.

## Deployment infrastructure

| Piece | Service | Tier |
|---|---|---|
| Web hosting | [Render](https://render.com) | Free web service |
| Database | [Neon](https://neon.tech) | Free Postgres |
| Source control | GitHub | — |
| Production server | Gunicorn | — |

See [`05-deployment.md`](05-deployment.md) for exactly how these are wired
together.
