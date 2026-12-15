# Login page

**Route:** `GET/POST /auth/login`
**Handler:** `auth.py` → `login()`
**Template:** `templates/auth/login.html`
**Access:** public (no login required — redirects to dashboard if already
logged in)

## Purpose

The entry point for a returning user. Collects email and password, verifies
them, and starts a session.

## What happens

1. User submits email + password
2. The route looks up a `User` row by email
3. `User.check_password()` verifies the submitted password against the
   stored PBKDF2 hash
4. On success: Flask-Login's `login_user()` is called, creating a signed
   session cookie, and the user is redirected to the dashboard
5. On failure: a flash error message is shown ("That email and password
   don't match any account.") and the form is re-rendered

## Database interaction

- **Reads:** `user` table (lookup by email)
- **Writes:** none (the session cookie is not a database write)

## Notes

- The form includes a CSRF token via Flask-WTF
- Passwords are never logged or stored in plain text
- The page used to pre-fill demo credentials for local testing — this was
  intentionally removed so the live, public version doesn't expose demo
  login details to real visitors
