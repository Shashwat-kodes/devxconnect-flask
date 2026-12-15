# Showcase page

**Routes:**
- `GET /showcase` — the public feed
- `POST /showcase/new` — publish a finished project
- `POST /showcase/<item_id>/like` — like/unlike an entry

**Handler:** `main.py` → `showcase()`, `new_showcase()`, `like_showcase()`
**Template:** `templates/showcase.html`
**Access:** requires login

## Purpose

A feed where developers publish finished projects (as opposed to the
Projects page, which is for *recruiting* help on an idea still in
progress) and other users can like them.

## What happens

- `showcase()` lists every `Showcase` entry, newest first, and which ones
  the current user has already liked
- `new_showcase()` requires a title (description/stack are optional) and
  creates one `Showcase` row
- `like_showcase()` toggles a like: if a `ShowcaseLike` already exists for
  this user+item, it's deleted (unlike); otherwise one is created (like)

## Database interaction

- **Reads/writes:** `showcase`, `showcase_like`

## Notes

- `ShowcaseLike` has a unique constraint on `(showcase_id, user_id)` at the
  database level, so even if application logic had a bug, the database
  itself prevents one user from liking the same entry twice
- This is a separate feature from Projects — Showcase is "done and shipped,"
  Projects is "looking for teammates"
