# Teams page

**Routes:**
- `GET /teams` — your teams + all other users (for inviting)
- `POST /teams/new` — create a team
- `POST /teams/<team_id>/invite` — directly invite a user to a team
- `POST /teams/<team_id>/apply` — apply to join a team
- `POST /teams/application/<app_id>/<action>` — team owner accepts/rejects
  an application

**Handler:** `main.py` → `teams()`, `new_team()`, `invite_to_team()`,
`apply_to_team()`, `respond_team_application()`
**Template:** `templates/teams.html`
**Access:** requires login

## Purpose

Create and manage teams, with two ways to grow membership: the owner
directly inviting someone, or anyone applying to an open role and the
owner approving it.

## Creating a team (`new_team`)

1. Requires a name; goal and open roles are optional
2. Creates the `Team` row, adds the creator as the first member
   (`team.members.append(current_user)`), and creates one `TeamOpenRole`
   row per listed role

## Direct invite (`invite_to_team`)

- Only the team owner can invite (`abort(403)` otherwise)
- Adds the chosen user straight to `team.members`, and removes the
  matching open role if one was specified

## Applying to join (`apply_to_team`)

- Any user can apply to a named role on a team, creating a
  `TeamApplication` with an optional note, `status="pending"`

## Owner response (`respond_team_application`)

- Only the team owner can respond (`abort(403)` otherwise)
- `accept` → adds the applicant to `team.members`, removes the matching
  open role, marks the application `accepted`
- `reject` → marks the application `rejected` (row is kept, unlike declined
  connections which are deleted)

## Database interaction

- **Reads/writes:** `team`, `team_open_role`, `team_application`,
  `team_members` (the many-to-many join table), `user`

## Notes

- A team can grow through *either* path (owner invites, or applicant
  applies and gets accepted) — both converge on the same `team.members`
  relationship
