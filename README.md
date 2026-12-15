# DevXConnect — Flask edition

DevXConnect is a developer-networking and team-recruitment platform: a place
for developers to build a profile, discover teammates by skill, connect,
recruit for projects and hackathons, and show off what they've built. This is
a Python + Flask rebuild of an original MERN-stack version, keeping the same
glassmorphism UI.

**Live demo:** https://devxconnect.pythonanywhere.com

| MERN version | This version |
|---|---|
| React.js frontend | Jinja2 templates + this CSS |
| Express.js API | Flask blueprints (`auth.py`, `main.py`) |
| MongoDB + Mongoose | SQLite + Flask-SQLAlchemy models (`models.py`) |
| JWT sessions | Flask-Login server-side sessions |
| bcrypt hashing | Werkzeug's `generate_password_hash` (PBKDF2) |
| — | Flask-WTF CSRF protection on every form |

## Features

- Registration and login (session-based auth, hashed passwords)
- Developer profiles: bio, skills with strength bars, GitHub/LinkedIn/portfolio
- Discover: search and filter developers by name, role, skill and availability
- Network: send, accept and decline connection requests
- Projects: post an idea with required roles, apply to a role
- Teams: create a team, invite developers, review and accept/reject applications
- Hackathons: browse events and register
- Showcase: publish finished projects and like others' work
- Blueprint page: architecture diagram and the MERN → Flask technology mapping

## Tech stack

**Backend**
- Python 3
- Flask 3.0 — web framework, app factory pattern (`app.py`)
- Flask-SQLAlchemy 3.1 — ORM over SQLAlchemy 2.x (`models.py`)
- Flask-Login 0.6 — session-based authentication
- Flask-WTF 1.2 — forms + CSRF protection
- Werkzeug — WSGI toolkit, PBKDF2 password hashing
- python-dotenv — loads `.env` in development
- Gunicorn — production WSGI server

**Database**
- SQLite for local development (`devxconnect.db`)
- PostgreSQL-ready for production (reads `DATABASE_URL`; `psycopg2-binary` driver included)

**Frontend**
- Jinja2 server-side templates (no separate JS framework — classic multi-page app)
- Hand-written CSS glassmorphism design system (`static/css/style.css`)

**Architecture**
- Application factory pattern (`create_app()` in `app.py`)
- Two blueprints: `auth.py` (`/auth/*` — register/login/logout) and
  `main.py` (every other route — dashboard, discover, network, projects,
  teams, hackathons, showcase, profile)
- MVC-ish split: Models (`models.py`) → Routes (`auth.py`, `main.py`) →
  Templates (`templates/*.html`)

## Database schema

All tables live in `models.py`, built with Flask-SQLAlchemy. Core entities:

- **User** — account + profile (name, email, password hash, role, location,
  bio, availability, GitHub/LinkedIn/portfolio links)
- **Skill** / **UserSkill** — a many-to-many between users and skills, with a
  per-user strength level (0–100)
- **Connection** — a request between two users (`requester_id`,
  `receiver_id`, `status`: pending/accepted/declined)
- **Project** / **ProjectRole** / **ProjectApplication** — a posted project
  idea, its open roles, and applications to each role
- **Team** / **TeamOpenRole** / **TeamApplication** — a team, its open roles,
  and applications to join (plus a `team_members` join table for accepted
  members)
- **Hackathon** / **HackathonParticipant** — an event and who registered
- **Showcase** / **ShowcaseLike** — a published finished project and who
  liked it

Every table uses an auto-incrementing integer primary key, and relationships
are enforced with foreign keys (e.g. `Connection.requester_id` →
`User.id`). See `models.py` for the full column list.

## Local setup

```bash
cd devxconnect_flask
python -m venv venv
venv\Scripts\activate              # macOS/Linux: source venv/bin/activate
pip install -r requirements.txt

$env:FLASK_APP="app.py"            # macOS/Linux: export FLASK_APP=app.py
flask init-db                      # creates the SQLite tables
flask seed                         # loads sample developers, projects, teams, hackathons

flask run                          # or: python app.py
```

Open http://127.0.0.1:5000 in your browser.

### Demo accounts (local only)

Every seeded account uses the password `password123`:

- aanya@example.com — Frontend Developer
- rohan@example.com — Backend Engineer
- sana@example.com — ML Engineer
- vikram@example.com — Full-Stack Developer (owns Team Nimbus and two projects' worth of activity)
- meera@example.com — UI/UX Designer
- arjun@example.com — DevOps Engineer
- ishita@example.com — Mobile Developer
- kabir@example.com — Backend Engineer

Or register a new account from the app itself.

> The live deployment at pythonanywhere.com is **not** seeded with this demo
> data — it starts empty so real visitors can register their own accounts.

## Project structure

```
devxconnect_flask/
  app.py          # application factory, CLI commands (init-db, seed)
  config.py       # configuration (database URI, secret key)
  extensions.py   # SQLAlchemy, Flask-Login, CSRF singletons
  models.py       # User, Connection, Project, Team, Hackathon, Showcase, ...
  auth.py         # /auth/register, /auth/login, /auth/logout
  main.py         # every other route (dashboard, discover, teams, ...)
  seed.py         # sample data (local dev only)
  wsgi.py         # production entrypoint (gunicorn wsgi:app)
  Procfile        # process declaration for Heroku-style hosts
  templates/      # Jinja2 templates, one per page
  static/css/     # the glassmorphism design system
```

## Deployment notes

- The development server (`flask run` / `python app.py`) is for local use
  only. In production it runs behind Gunicorn: `gunicorn wsgi:app`.
- To point at Postgres instead of SQLite, set the `DATABASE_URL` environment
  variable (e.g. `postgresql://user:pass@host/devxconnect`) — no code changes
  needed, `config.py` reads it directly (and normalizes the legacy
  `postgres://` scheme some providers still use).
- Set a real `SECRET_KEY` environment variable in production — `config.py`
  only falls back to an insecure default for local development.
- Every POST form includes a CSRF token via Flask-WTF.
- On first deploy, run `flask init-db` once to create tables (skip
  `flask seed` so the live site starts empty for real users).
