# Register page

**Route:** `GET/POST /auth/register`
**Handler:** `auth.py` → `register()`
**Template:** `templates/auth/register.html`
**Access:** public

## Purpose

Creates a new developer account.

## What happens

1. User submits full name, email, password, and picks a "primary role"
   (e.g. Backend Engineer, UI/UX Designer) from a fixed dropdown list
2. The route validates that name, email and password were all provided
3. Checks the email isn't already registered
4. Hashes the password with `generate_password_hash` (PBKDF2) via
   `User.set_password()`
5. Creates the `User` row with a default `availability` of "Open to teams"
6. Logs the new user in immediately (`login_user()`) and redirects to the
   dashboard with a welcome flash message

## Database interaction

- **Reads:** `user` table (uniqueness check on email)
- **Writes:** inserts one new `user` row

## Notes

- Password requires a minimum of 8 characters (enforced both client-side
  via the `minlength` attribute and should be validated server-side)
- The "primary role" list is a fixed set of options rendered from the
  route's `roles` context variable
