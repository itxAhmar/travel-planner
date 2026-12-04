# TravelPlanner Pro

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

```bash
pip install -r requirements.txt
python app.py
```

Then open http://localhost:5000

The SQLite database (`instance/travel.db`) is created automatically on first
start and seeded with the demo admin, destinations, transports and hotels.

### Demo login

| Role  | Username | Password  |
|-------|----------|-----------|
| Admin | `admin`  | `admin123` |

### Environment variables

- `SECRET_KEY` — Flask secret key (a dev-only fallback is used if unset;
  set a real one before any deployment)
- `FLASK_DEBUG=1` — enable debug mode (off by default)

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
