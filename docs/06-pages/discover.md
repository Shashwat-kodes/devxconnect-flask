# Discover page

**Route:** `GET /discover`
**Handler:** `main.py` → `discover()`
**Template:** `templates/discover.html`
**Access:** requires login

## Purpose

Search and filter other developers to find potential teammates.

## What happens

1. Reads query parameters from the URL: `q` (free-text search), `role`,
   `avail` (availability), and `skill` (one or more, multi-select)
2. Builds a SQLAlchemy query against `User`, excluding the current user
3. Free-text search (`q`) matches name, role, or location (case-insensitive,
   `ilike`)
4. `role` and `avail` filters are exact matches
5. Skill filtering happens in Python after the database query, since it
   needs to check that a user has *all* selected skills
6. For each result, looks up whether a `Connection` already exists with the
   current user (and its status: pending/accepted), so the template can
   show the right button state ("Connect" vs "Pending" vs "Connected")

## Database interaction

- **Reads:** `user`, `skill`, `connection`
- **Writes:** none directly (the "Connect" button submits to a different
  route, see [`network.md`](network.md))

## Notes

- Filter dropdowns (`all_roles`, `all_skills`) are populated dynamically
  from whatever actually exists in the database, not a hardcoded list
