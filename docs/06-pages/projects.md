# Projects page

**Routes:**
- `GET /projects` — list all projects
- `POST /projects/new` — publish a new project
- `POST /projects/apply/<role_id>` — apply to an open role

**Handler:** `main.py` → `projects()`, `new_project()`, `apply_project_role()`
**Template:** `templates/projects.html`
**Access:** requires login

## Purpose

A feed of project ideas other developers have posted, each with one or more
open roles that anyone can apply to.

## Creating a project (`new_project`)

1. Requires a title, a description, and at least one role (comma-separated
   input, e.g. "Backend Engineer, UI/UX Designer")
2. Creates one `Project` row, then one `ProjectRole` row per role listed
3. Fails with a flash error if title/description/roles are missing

## Applying to a role (`apply_project_role`)

1. A project owner cannot apply to their own project's role
2. Prevents duplicate applications to the same role by the same user
3. Creates a `ProjectApplication` row with `status="pending"`

## Database interaction

- **Reads:** `project`, `project_role`, `project_application` (to know
  which roles the current user already applied to, so the button can show
  "Applied")
- **Writes:** inserts into `project`, `project_role`, `project_application`

## Notes

- There is currently no UI for a project owner to review/accept/reject
  applications to a project role (unlike teams, which do have this flow —
  see [`teams.md`](teams.md)) — applications are recorded but not yet acted
  on from this page
