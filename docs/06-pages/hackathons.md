# Hackathons page

**Routes:**
- `GET /hackathons` — list all hackathons
- `POST /hackathons/<hack_id>/join` — register for one

**Handler:** `main.py` → `hackathons()`, `join_hackathon()`
**Template:** `templates/hackathons.html`
**Access:** requires login

## Purpose

Browse hackathon events (name, organizer, date, mode, prize, theme, tags)
and register to participate.

## What happens

- `hackathons()` loads every `Hackathon` row, which registrations the
  current user has already made (`joined_ids`), and the full participant
  list per hackathon (so the page can show who else is going)
- `join_hackathon()` creates a `HackathonParticipant` row linking the user
  to the event, guarding against duplicate registration

## Database interaction

- **Reads:** `hackathon`, `hackathon_participant`
- **Writes:** inserts into `hackathon_participant`

## Notes

- Hackathon listings themselves are not created through the UI — they're
  seeded directly (see `seed.py` for local demo data). There is currently
  no "create a hackathon" form; this page is read + register only.
