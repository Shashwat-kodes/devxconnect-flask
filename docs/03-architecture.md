# Architecture

## File structure

```
devxconnect_flask/
  app.py          # application factory, CLI commands (init-db, seed)
  config.py       # configuration (database URI, secret key)
  extensions.py   # SQLAlchemy, Flask-Login, CSRF singletons
  models.py       # every database table, as Python classes
  auth.py         # /auth/register, /auth/login, /auth/logout
  main.py         # every other route (dashboard, discover, teams, ...)
  seed.py         # sample data for local development only
  wsgi.py         # production entrypoint (gunicorn wsgi:app)
  Procfile        # process declaration for Heroku-style hosts
  templates/      # Jinja2 templates, one per page
  static/css/     # the glassmorphism design system
```

## The application factory pattern

`app.py` defines `create_app()`, a function that builds and configures the
Flask app rather than creating it as a bare module-level object. Inside it:

1. Loads config from `config.py`
2. Initializes extensions (`db`, `login_manager`, `csrf`) against the app
3. Registers the two blueprints (`auth_bp`, `main_bp`)
4. Registers a `context_processor` that injects helper data (avatar
   gradients, pending connection-request badge count) into every template
5. Registers two CLI commands: `flask init-db` and `flask seed`

`app = create_app()` is then called once at module level, producing the
actual WSGI application object that Gunicorn/Flask's dev server run.

## Blueprints

Flask blueprints let routes be split into separate files and registered
onto one app. This project uses two:

- **`auth_bp`** (`auth.py`) — everything under `/auth/*`: register, login,
  logout. Handles password hashing and session creation.
- **`main_bp`** (`main.py`) — every other route: dashboard, discover,
  network, profile, projects, teams, hackathons, showcase, blueprint page.

## Request flow (example: sending a connection request)

1. Browser submits a POST to `/network/connect/<user_id>` (from the
   Discover page's "Connect" button)
2. Flask-WTF validates the CSRF token included in the form
3. Flask-Login's `@login_required` decorator confirms the user has an
   active session; `current_user` is available
4. The route handler in `main.py` checks whether a `Connection` already
   exists between the two users, and if not, creates one via SQLAlchemy
5. `db.session.commit()` writes it to the database (SQLite locally,
   Postgres in production)
6. A flash message is queued, and the browser is redirected back
7. The next page render reads the flash message and the updated connection
   state directly from the database

Every state-changing action in the app (connect, accept/decline, create
project, apply to a role, create a team, join a hackathon, publish to
showcase, like) follows this same pattern: a POST route, a CSRF-protected
form, a database write through SQLAlchemy, then a redirect.

## Authentication flow

1. `auth.py`'s `/auth/register` route creates a `User` row with a hashed
   password (`generate_password_hash`, PBKDF2 via Werkzeug) — the plain
   password is never stored
2. `/auth/login` looks up the user by email and calls `check_password_hash`
   to verify it, then calls Flask-Login's `login_user()`, which stores the
   user's ID in a signed session cookie
3. `app.py` registers a `user_loader` callback so Flask-Login can look the
   full `User` object back up from that ID on every request
4. `@login_required` on a route redirects anonymous visitors to the login
   page automatically
5. `/auth/logout` calls `logout_user()`, clearing the session
