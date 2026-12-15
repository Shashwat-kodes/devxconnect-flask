# Network page

**Routes:**
- `GET /network` — the page itself
- `POST /network/connect/<user_id>` — send a connection request
- `POST /network/respond/<conn_id>/<action>` — accept or decline a request

**Handler:** `main.py` → `network()`, `connect()`, `respond_connection()`
**Template:** `templates/network.html`
**Access:** requires login

## Purpose

Manage connection requests: see who's waiting on you, who you're waiting
on, and who you're already connected with.

## What it shows

- **Incoming** — pending requests sent *to* the current user
- **Sent** — pending requests the current user sent, still awaiting a
  response
- **Connections** — accepted connections (the other person in each one)

## Sending a request (`connect`)

1. Triggered from the Discover page's "Connect" button
2. Rejects connecting to yourself (`abort(400)`)
3. Checks `connection_between()` (a helper that looks either direction —
   requester→receiver or receiver→requester) to avoid duplicate requests
4. If none exists, creates a `Connection` row with `status="pending"` and
   an optional message

## Responding (`respond_connection`)

1. Only the receiver of the request is authorized to respond
   (`abort(403)` otherwise)
2. `accept` → sets `status="accepted"`
3. `decline` → deletes the `Connection` row outright (declined requests
   aren't kept)

## Database interaction

- **Reads/writes:** `connection` table only

## Notes

- There is no "cancel a sent request" action from the sender's side in the
  current UI — only the receiver can accept/decline
