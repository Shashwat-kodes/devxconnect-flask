# Database Schema

All tables are defined in `models.py` as SQLAlchemy model classes. SQLAlchemy
(the ORM) turns each class into a real SQL table — this works identically
whether the underlying database engine is SQLite (local) or PostgreSQL
(production).

## Tables

### `user`
The core account/profile table.

| Column | Type | Notes |
|---|---|---|
| id | Integer | Primary key |
| name | String(80) | |
| email | String(120) | Unique |
| password_hash | String(255) | PBKDF2 hash, never the raw password |
| role | String(80) | e.g. "Backend Engineer" |
| location | String(80) | |
| bio | Text | |
| availability | String(30) | "Open to teams" / "Hackathons" / "Busy" |
| github / linkedin / portfolio | String(120) | Profile links |
| created_at | DateTime | |

### `skill` / `user_skill`
A many-to-many between users and skills.

- `skill`: `id`, `name` (unique)
- `user_skill`: `id`, `user_id` (FK → user), `skill_id` (FK → skill),
  `level` (0-100, shown as a strength bar on the profile page)

### `connection`
A connection request between two users.

| Column | Notes |
|---|---|
| requester_id | FK → user |
| receiver_id | FK → user |
| message | Optional note sent with the request |
| status | `pending` / `accepted` / declined rows are deleted outright |

### `project` / `project_role` / `project_application`
- `project`: a posted idea (`owner_id` FK → user, title, description, stack,
  status)
- `project_role`: an open role on a project (FK → project)
- `project_application`: a user applying to a role (FK → project_role,
  FK → user, status)

### `team` / `team_open_role` / `team_application` / `team_members`
- `team`: `owner_id` (FK → user), name, goal
- `team_open_role`: an open role on a team (FK → team)
- `team_application`: a join request (FK → team, applicant FK → user,
  role_name, note, status)
- `team_members`: a plain join table (no own primary key) linking accepted
  members (`team_id`, `user_id`) — a many-to-many between `team` and `user`

### `hackathon` / `hackathon_participant`
- `hackathon`: name, organizer, event_date, mode, prize, theme, tags
- `hackathon_participant`: a registration (FK → hackathon, FK → user)

### `showcase` / `showcase_like`
- `showcase`: a published finished project (`owner_id` FK → user, title,
  description, stack)
- `showcase_like`: a like (FK → showcase, FK → user), with a unique
  constraint on `(showcase_id, user_id)` so a user can't like the same
  project twice

## Relationships summary

- Every `*_id` foreign key column enforces referential integrity at the
  database level (e.g. you cannot create a `Connection` pointing at a
  `User` that doesn't exist)
- `User` ↔ `Team` is many-to-many via the `team_members` join table
- `User` ↔ `Skill` is many-to-many via `user_skill`, with an extra `level`
  attribute on the relationship itself
- Everything else is a straightforward one-to-many (one user owns many
  projects, one project has many roles, one role has many applications,
  etc.)

## How to inspect the real data

- **Local (SQLite):** open `devxconnect.db` with
  [DB Browser for SQLite](https://sqlitebrowser.org/) — "Database Structure"
  tab shows the schema, "Browse Data" shows real rows.
- **Production (Postgres on Neon):** log into the Neon console, open the
  project, and use its built-in SQL editor, or connect with any Postgres
  client using the connection string from Neon's dashboard.
