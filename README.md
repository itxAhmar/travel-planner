# TravelPlanner Pro

**Version 1.1.0** · Built by Muhammad Ahmar

A Flask web app to plan trips across Pakistan — browse destinations, pick
transport and a hotel, book a trip with a payment method, and let an admin
approve bookings. Liquid premium glass UI with a looping video background
and real photos of each destination. "Biomos sunset orange/peach"
design: an exact 5-colour palette (#2b1608, #7c2d12, #f97316,
#fdba74, #fff7ed) used for every screen, pill buttons,
photo-forward rounded destination cards, a dotted route-map motif,
a palette swatch strip in the footer, and a looping video
background.

## Features

- **Destinations** — 6 Pakistani destinations with real photos, prices and
  Font Awesome icons (Islamabad, Murree, Lahore, Karachi, Hunza, Skardu)
- **Transport** — Bus, Train, Flight, Private Car with per-option pricing
- **Hotels** — Luxury, Standard, Budget, Guest House with star ratings
- **Booking** — destination + transport + hotel + payment method
  (Cash, Credit Card +2% fee, Digital Wallet −5% discount) with a live
  total calculator; bookings need admin approval
- **User accounts** — register / login (passwords hashed with Werkzeug
  scrypt), personal dashboard with booking stats, cancel pending bookings
- **Admin panel** — dashboard stats, approve / reject / delete bookings,
  manage destinations (add / edit / toggle active), manage users
- **Design** — "Biomos sunset orange/peach": an exact 5-colour
  palette (#2b1608 deep warm brown, #7c2d12 burnt terracotta,
  #f97316 sunset orange, #fdba74 peach, #fff7ed warm cream) used as
  the only design tokens, pill buttons, photo-forward rounded cards,
  dotted route-map motif in the hero, a 5-swatch palette strip in
  the footer, looping video background, fully self-hosted
  Font Awesome (no CDN)
- **Virtual fitting room (home page)** — a premium 3D-website style
  layout: a central hero stage (looping video + featured destination,
  Hunza) with floating glass cards around it (6 photo destination
  cards, 4 transport cards, 4 hotel cards), category pills on top
  (All / Places / Transport / Hotels) that filter and highlight the
  matching cards live, a giant outlined "TRAVEL" word behind the
  hero, and a bottom bar showing the live selection with its total.
  Clicking a card selects that option live and updates the bottom
  bar; "Book This Trip" carries the selection into the booking form
  (pre-selected, same form and booking flow as before).

## Tech stack

- Python 3.12, Flask 3.1, Flask-SQLAlchemy 3.1, SQLite
- HTML / CSS / JavaScript (single template, no frontend build step)
- Font Awesome 6 (self-hosted in `static/vendor/fontawesome/`)

## How to run

Set two environment variables before the first start: `SECRET_KEY` (a long
random value) and `ADMIN_PASSWORD` (the first admin's password — at least
10 characters with a letter and a digit). Optionally set `ADMIN_USERNAME`
(default `admin`) and `ADMIN_EMAIL`. There is **no seeded default admin**:
if `ADMIN_PASSWORD` is not set, no admin account is created.

### Windows

```powershell
py -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
$env:SECRET_KEY = "a-long-random-secret"
$env:ADMIN_PASSWORD = "choose-a-strong-admin-password1"
python app.py
```

### Apple / macOS

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
export SECRET_KEY="a-long-random-secret"
export ADMIN_PASSWORD="choose-a-strong-admin-password1"
python app.py
```

### Linux

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
export SECRET_KEY="a-long-random-secret"
export ADMIN_PASSWORD="choose-a-strong-admin-password1"
python app.py
```

Then open http://localhost:5000

The SQLite database (`instance/travel.db`) is created automatically on first
start and seeded with destinations, transports and hotels. The admin
account is created from the `ADMIN_*` environment variables on first run
only. If an old database still contains the former seeded default admin,
setting `ADMIN_PASSWORD` and restarting rotates that account's password to
the environment value.

### Environment variables

- `SECRET_KEY` — Flask secret key. Without it an ephemeral per-process
  development key is generated (sessions reset on restart); with
  `APP_ENV=production` (or `FLASK_ENV=production`) it is required and the
  app refuses to start without it.
- `ADMIN_PASSWORD` — first-run admin password (required to create an admin).
- `ADMIN_USERNAME` / `ADMIN_EMAIL` — optional first-run admin identity.
- `DATABASE_URL` — optional SQLAlchemy database URI override.
- `FLASK_DEBUG=1` — enable debug mode (off by default).

### Security notes

- All state-changing actions (approve / reject / delete / toggle / cancel /
  logout) are POST-only and protected by a per-session CSRF token.
- Every admin route checks the logged-in user's stored `is_admin` flag
  server-side; public registration always creates a normal user.
- Passwords must be at least 10 characters with a letter and a digit, and
  are stored as Werkzeug scrypt hashes.

Run the security regression tests with:

```bash
python -m unittest discover -s tests -v
```

## Photos & video background

- Destination photos (`static/images/`) are real photos of the actual
  places, sourced from Wikimedia Commons (freely licensed, CC BY / CC BY-SA).
  See `ATTRIBUTION.md` for the exact file pages and authors.
- The looping background video (`static/video/bg.mp4`, 28 s) is a free
  Pexels stock clip by K — "Low Lying Clouds Covers The Mountain Side"
  (aerial clouds over misty mountains), re-encoded to 720p and shown
  under a warm brown overlay so the cream UI stays readable.

## Project structure

```
app.py                  Flask app, models, routes, seed data
requirements.txt
templates/index.html    Single template for every page
static/style.css        Biomos sunset design system (5-colour palette)
                        + virtual fitting room (giant outlined TRAVEL,
                        category pills, floating glass cards, bottom bar)
static/script.js        Alerts, total calculator, counters
                        + fitting-room live selection (pills filter,
                        card select, bottom bar, booking-form restore)
static/images/          Real destination photos
static/video/bg.mp4     Looping ambient background video
static/vendor/          Self-hosted Font Awesome
```

---

Built by Muhammad Ahmar — https://github.com/itxAhmar
