# Blueprint page

**Route:** `GET /blueprint`
**Handler:** `main.py` → `blueprint_page()`
**Template:** `templates/blueprint.html`
**Access:** requires login

## Purpose

An in-app "how this is built" page — a visual architecture diagram and a
technology-stack table, aimed at anyone (a professor, a reviewer, a curious
user) who wants to understand what's under the hood without reading the
source code.

## What it shows

- **System architecture diagram**: a simple three-node flow —
  Jinja2/HTML/CSS templates → Flask application (routes, auth, business
  logic) → SQLite database (noting it's swappable for Postgres/MySQL in
  production)
- **Entity list**: every major database table/model, shown as a row of tags
- **Technology stack table**: every technology used and its purpose
  (Flask, Jinja2, Flask-SQLAlchemy, Flask-Login, Werkzeug security,
  Flask-WTF, Git/GitHub)

## Database interaction

None — this page is entirely static content describing the system, not
reading live data.

## Notes

- This page is purely informational/documentation-in-the-app; it has no
  forms or state-changing actions
- The written documentation in this `docs/` folder expands on everything
  summarized visually on this page
