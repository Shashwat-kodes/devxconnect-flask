# DevXConnect — Flask edition

The same DevXConnect project (developer networking, team recruitment and
collaboration) rebuilt on a Python + Flask stack instead of MERN, with the
same glassmorphism look as the HTML prototype.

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

## Setup

```bash
cd devxconnect_flask
python3 -m venv venv
source venv/bin/activate          # Windows: venv\Scripts\activate
pip install -r requirements.txt

export FLASK_APP=app.py           # Windows (PowerShell): $env:FLASK_APP="app.py"
flask init-db                     # creates the SQLite tables
flask seed                        # loads sample developers, projects, teams, hackathons

flask run                         # or: python app.py
```

Open http://127.0.0.1:5000 in your browser.

## Demo accounts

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

## Project structure

```
devxconnect_flask/
  app.py          # application factory, CLI commands (init-db, seed)
  config.py       # configuration (database URI, secret key)
  extensions.py   # SQLAlchemy, Flask-Login, CSRF singletons
  models.py       # User, Connection, Project, Team, Hackathon, Showcase, ...
  auth.py         # /auth/register, /auth/login, /auth/logout
  main.py         # every other route (dashboard, discover, teams, ...)
  seed.py         # sample data
  templates/      # Jinja2 templates, one per page
  static/css/     # the glassmorphism design system
```

## Notes for the demo

- The database is a single SQLite file (`devxconnect.db`), created by
  `flask init-db`. Delete it and re-run `init-db` + `seed` to reset the data.
- To point at Postgres/MySQL instead, set the `DATABASE_URL` environment
  variable (e.g. `postgresql://user:pass@localhost/devxconnect`) before
  running — no code changes needed, since Flask-SQLAlchemy reads it from
  `config.py`.
- The development server (`flask run` / `python app.py`) is for local use
  only. For a real deployment, run it behind a WSGI server such as
  gunicorn: `gunicorn -w 4 "app:app"`.
- Every POST form includes a CSRF token via Flask-WTF.
