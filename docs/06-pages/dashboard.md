# Dashboard

**Route:** `GET /dashboard`
**Handler:** `main.py` → `dashboard()`
**Template:** `templates/dashboard.html`
**Access:** requires login

## Purpose

The logged-in user's home/landing page — a summary of their activity and
quick entry points into the rest of the app.

## What it shows

- **Connections** — count of accepted connections
- **Requests waiting** — count of pending incoming connection requests
- **Team applications** — count of pending applications to teams the user
  owns
- **Active projects** — count of projects the user owns
- **Recommended for you** — up to 3 users the current user isn't already
  connected to and who aren't marked "Busy"
- **Upcoming hackathons** — up to 3 hackathons

## Database interaction

- **Reads only** — aggregates counts and small lists from `connection`,
  `team_application`, `project`, `user` and `hackathon`; writes nothing
  itself

## Notes

- `/` (the site root) redirects here automatically if the visitor is
  already logged in, or to the login page otherwise
- The "pending connection request" badge shown in the navigation bar on
  every page (not just the dashboard) is computed once per request in
  `app.py`'s `inject_helpers()` context processor
