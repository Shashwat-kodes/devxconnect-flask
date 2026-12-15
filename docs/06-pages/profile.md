# Profile page

**Routes:**
- `GET /profile` — your own profile
- `GET /profile/<user_id>` — view someone else's profile
- `POST /profile/edit` — update your bio
- `POST /profile/skill` — add a skill

**Handler:** `main.py` → `profile()`, `edit_profile()`, `add_skill()`
**Template:** `templates/profile.html`
**Access:** requires login

## Purpose

Shows a developer's public profile: bio, skills with strength bars,
GitHub/LinkedIn/portfolio links, their posted projects (if viewing your own)
and showcase entries.

## What happens

- Visiting `/profile` with no ID shows your own profile (`is_me = True`,
  editable)
- Visiting `/profile/<id>` shows someone else's (read-only, but shows the
  connection status between you and them)
- **Editing the bio**: a simple form POST that overwrites `User.bio`
- **Adding a skill**: looks up or creates a `Skill` row by name (skills are
  shared/deduplicated across all users), then creates a `UserSkill` linking
  row with a strength `level` (defaults to 60 if not provided)

## Database interaction

- **Reads:** `user`, `project` (if own profile), `showcase`
- **Writes:** `user.bio`, `skill` (if new), `user_skill` (new skill link)

## Notes

- A user cannot add the same skill twice — `add_skill()` checks
  `current_user.skill_names()` first
- Skills are a genuinely shared table (`Skill`) — adding "Docker" as a skill
  reuses the existing `Skill` row if another user already added it, rather
  than creating a duplicate
