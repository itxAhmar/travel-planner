# Changelog

## 1.1.0 — 2026-12-18

### Security
- State-changing admin/user actions (approve, reject, delete booking,
  delete user, toggle destination, cancel booking, logout) are now
  POST-only; the templates use POST forms instead of GET links.
- Added per-session CSRF protection on every state-changing request;
  requests with a missing/invalid token are rejected with `400`.
- Removed the seeded default admin (`admin` / `admin123`). The first
  admin is created only from `ADMIN_PASSWORD` (plus optional
  `ADMIN_USERNAME` / `ADMIN_EMAIL`) on first run; a legacy default
  password is rotated to the environment value on restart.
- Removed the known `dev-only-change-me` secret fallback: an ephemeral
  per-process key is used in development, and `SECRET_KEY` is required
  when `APP_ENV=production` or `FLASK_ENV=production`.
- Stronger password policy: at least 10 characters with a letter and a
  digit (passwords were already stored as Werkzeug scrypt hashes).
- Admin authorization now checks the stored `is_admin` flag in the
  database on every admin route, instead of trusting a session flag.

### Added
- Regression tests (`tests/test_security.py`) for unauthorized admin
  access, CSRF rejection, GET-mutation rejection, weak passwords, and
  the absence of a seeded default admin.
- README setup instructions ordered Windows → Apple/macOS → Linux.

Built by Muhammad Ahmar.
