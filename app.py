import os
import re
import secrets
from functools import wraps
from flask import Flask, render_template, request, redirect, url_for, flash, session, abort
from flask_sqlalchemy import SQLAlchemy
from werkzeug.security import generate_password_hash, check_password_hash
from datetime import datetime

__version__ = "1.1.0"

app = Flask(__name__)
# Secret key from the environment in production. Without it, an ephemeral
# per-process key is generated for local development only (sessions reset
# on restart) - never a known constant. In production
# (APP_ENV=production or FLASK_ENV=production) SECRET_KEY is required.
_secret = os.environ.get('SECRET_KEY')
if not _secret:
    if os.environ.get('APP_ENV') == 'production' or os.environ.get('FLASK_ENV') == 'production':
        raise RuntimeError('SECRET_KEY environment variable is required in production')
    _secret = secrets.token_hex(32)
app.secret_key = _secret
app.config['SESSION_COOKIE_HTTPONLY'] = True
app.config['SESSION_COOKIE_SAMESITE'] = 'Lax'
app.config['SQLALCHEMY_DATABASE_URI'] = os.environ.get('DATABASE_URL', 'sqlite:///travel.db')
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db = SQLAlchemy(app)

# ==================== SECURITY HELPERS ====================
def csrf_token():
    """Return (creating if needed) the per-session CSRF token."""
    token = session.get('_csrf_token')
    if not token:
        token = secrets.token_urlsafe(32)
        session['_csrf_token'] = token
    return token

app.jinja_env.globals['csrf_token'] = csrf_token

@app.before_request
def csrf_protect():
    """Reject state-changing requests without a valid CSRF token."""
    if request.method in ('POST', 'PUT', 'PATCH', 'DELETE'):
        expected = session.get('_csrf_token', '')
        supplied = (request.form.get('csrf_token')
                    or request.headers.get('X-CSRFToken', ''))
        if not expected or not supplied or not secrets.compare_digest(expected, supplied):
            abort(400, description='Invalid or missing CSRF token.')

def current_user():
    """Load the logged-in user from the database (never trust session flags)."""
    uid = session.get('user_id')
    if uid is None:
        return None
    return db.session.get(User, uid)

def login_required(f):
    @wraps(f)
    def wrapped(*args, **kwargs):
        if current_user() is None:
            session.clear()
            return redirect(url_for('login'))
        return f(*args, **kwargs)
    return wrapped

def admin_required(f):
    @wraps(f)
    def wrapped(*args, **kwargs):
        user = current_user()
        if user is None or not user.is_admin:
            session.pop('is_admin', None)
            return redirect(url_for('login'))
        return f(*args, **kwargs)
    return wrapped

def password_is_strong(password):
    """At least 10 characters with a letter and a digit."""
    return (len(password) >= 10
            and re.search(r'[A-Za-z]', password)
            and re.search(r'\d', password))


# ==================== DATABASE MODELS ====================
class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    email = db.Column(db.String(120))
    password = db.Column(db.String(200), nullable=False)
    is_admin = db.Column(db.Boolean, default=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

class Destination(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    description = db.Column(db.Text)
    price = db.Column(db.Integer, default=5000)
    # Font Awesome icon class, e.g. "fa-solid fa-landmark"
    icon = db.Column(db.String(60), default="fa-solid fa-location-dot")
    # Photo filename under static/images/, e.g. "islamabad.jpg"
    image = db.Column(db.String(100), default="")
    status = db.Column(db.String(20), default="active")

class Transport(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(50), nullable=False)
    price = db.Column(db.Integer, nullable=False)
    icon = db.Column(db.String(60), default="fa-solid fa-car")

class Hotel(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    category = db.Column(db.String(50))
    price = db.Column(db.Integer, nullable=False)
    # Star rating as a plain number string, e.g. "5" (rendered as FA stars)
    stars = db.Column(db.String(20))
    icon = db.Column(db.String(60), default="fa-solid fa-hotel")

class Booking(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), nullable=False)
    destination = db.Column(db.String(200), nullable=False)
    transport = db.Column(db.String(200), nullable=False)
    hotel = db.Column(db.String(200), nullable=False)
    total = db.Column(db.Integer, nullable=False)
    payment_method = db.Column(db.String(50))
    status = db.Column(db.String(20), default="pending")
    booking_date = db.Column(db.DateTime, default=datetime.utcnow)

# ==================== OOP CLASSES ====================
class TravelSystem:
    @staticmethod
    def get_destinations():
        return Destination.query.filter_by(status='active').all()

    @staticmethod
    def get_transports():
        return Transport.query.all()

    @staticmethod
    def get_hotels():
        return Hotel.query.all()

    @staticmethod
    def calculate_total(trans_id, hotel_id, dest_id, payment_method="1"):
        trans = Transport.query.get(trans_id)
        hotel = Hotel.query.get(hotel_id)
        dest = Destination.query.get(dest_id)
        base_total = (trans.price if trans else 0) + (hotel.price if hotel else 0) + (dest.price if dest else 0)

        # Apply payment method fees/discounts
        if payment_method == "2":  # Credit Card +2%
            return int(base_total * 1.02)
        elif payment_method == "3":  # Digital Wallet -5%
            return int(base_total * 0.95)
        return base_total  # Cash - no change

class PaymentProcessor:
    @staticmethod
    def process(method, amount):
        if method == "1":
            return f"Cash Payment of Rs {amount:,}"
        elif method == "2":
            fee = int(amount * 0.02)
            return f"Card Payment of Rs {amount:,} (+2% fee: Rs {fee:,})"
        elif method == "3":
            discount = int(amount * 0.05)
            return f"Digital Wallet Payment of Rs {amount:,} (-5% discount: Rs {discount:,})"
        return "Invalid Payment"

# ==================== ROUTES ====================
@app.route('/')
def home():
    destinations = Destination.query.filter_by(status='active').limit(6).all()
    transports = Transport.query.all()
    hotels = Hotel.query.all()
    # Featured destination for the fitting-room stage (Hunza if present).
    featured = next((d for d in destinations if d.name == 'Hunza'), destinations[0] if destinations else None)
    return render_template('index.html', page='home', destinations=destinations,
                           transports=transports, hotels=hotels, featured=featured)

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form.get('username', '').strip()
        password = request.form.get('password', '')

        if not username or not password:
            flash('Please fill all fields!', 'error')
            return render_template('index.html', page='login')

        # Check user in database (including admin)
        user = User.query.filter_by(username=username).first()
        if user and check_password_hash(user.password, password):
            session['username'] = username
            session['is_admin'] = user.is_admin
            session['user_id'] = user.id
            if user.is_admin:
                flash('Welcome Administrator!', 'success')
                return redirect(url_for('admin_dashboard'))
            else:
                flash(f'Welcome back, {username}!', 'success')
                return redirect(url_for('user_dashboard'))

        flash('Invalid credentials!', 'error')

    return render_template('index.html', page='login')

@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        username = request.form.get('username', '').strip()
        email = request.form.get('email', '').strip()
        password = request.form.get('password', '')

        if not username or not email or not password:
            flash('Please fill all fields!', 'error')
            return redirect(url_for('register'))

        if not password_is_strong(password):
            flash('Password must be at least 10 characters and include a letter and a digit!', 'error')
            return redirect(url_for('register'))

        if User.query.filter_by(username=username).first():
            flash('Username already exists!', 'error')
            return redirect(url_for('register'))

        if User.query.filter_by(email=email).first():
            flash('Email already registered!', 'error')
            return redirect(url_for('register'))

        hashed = generate_password_hash(password)
        new_user = User(username=username, email=email, password=hashed, is_admin=False)  # public registration is never admin
        db.session.add(new_user)
        db.session.commit()

        flash('Registration successful! Please login.', 'success')
        return redirect(url_for('login'))

    return render_template('index.html', page='register')

@app.route('/logout', methods=['POST'])
def logout():
    session.clear()
    flash('Logged out successfully!', 'info')
    return redirect(url_for('home'))

# ==================== USER ROUTES ====================
@app.route('/user/dashboard')
@login_required
def user_dashboard():

    username = session['username']
    bookings = Booking.query.filter_by(username=username).order_by(Booking.booking_date.desc()).all()
    approved = Booking.query.filter_by(username=username, status='approved').count()
    pending = Booking.query.filter_by(username=username, status='pending').count()
    total_spent = sum(b.total for b in bookings if b.status == 'approved')

    return render_template('index.html', page='user_dashboard',
                         bookings=bookings, approved=approved,
                         pending=pending, total_spent=total_spent)

@app.route('/user/book', methods=['GET', 'POST'])
@login_required
def user_book():
    destinations = Destination.query.filter_by(status='active').all()
    transports = Transport.query.all()
    hotels = Hotel.query.all()

    # Pre-selection from the home fitting room (?destination=&transport=&hotel=)
    try:
        selected_dest = int(request.args.get('destination', 0) or 0) or None
    except ValueError:
        selected_dest = None
    try:
        selected_trans = int(request.args.get('transport', 0) or 0) or None
    except ValueError:
        selected_trans = None
    try:
        selected_hotel = int(request.args.get('hotel', 0) or 0) or None
    except ValueError:
        selected_hotel = None

    if request.method == 'POST':
        username = session['username']

        dest_id = request.form.get('destination')
        trans_id = request.form.get('transport')
        hotel_id = request.form.get('hotel')
        payment = request.form.get('payment')

        # Validation
        if not all([dest_id, trans_id, hotel_id, payment]):
            flash('Please select all options!', 'error')
            return redirect(url_for('user_book'))

        try:
            dest_id = int(dest_id)
            trans_id = int(trans_id)
            hotel_id = int(hotel_id)
        except (ValueError, TypeError):
            flash('Invalid selection!', 'error')
            return redirect(url_for('user_book'))

        dest = Destination.query.get(dest_id)
        trans = Transport.query.get(trans_id)
        hotel = Hotel.query.get(hotel_id)

        if not all([dest, trans, hotel]):
            flash('Invalid selection!', 'error')
            return redirect(url_for('user_book'))

        # Calculate total with payment method
        total = TravelSystem.calculate_total(trans_id, hotel_id, dest_id, payment)

        payment_label = "Cash" if payment == "1" else "Card" if payment == "2" else "Wallet"

        new_booking = Booking(
            username=username,
            destination=dest.name,
            transport=trans.name,
            hotel=f"{hotel.name} ({hotel.stars} Star)",
            total=total,
            payment_method=payment_label,
            status="pending"
        )
        db.session.add(new_booking)
        db.session.commit()

        flash('Booking request submitted! Waiting for admin approval.', 'info')
        return redirect(url_for('user_dashboard'))

    return render_template('index.html', page='user_book',
                         destinations=destinations,
                         transports=transports,
                         hotels=hotels,
                         selected_dest=selected_dest,
                         selected_trans=selected_trans,
                         selected_hotel=selected_hotel)

@app.route('/user/cancel/<int:bid>', methods=['POST'])
@login_required
def user_cancel(bid):

    booking = Booking.query.get(bid)
    if booking and booking.username == session['username'] and booking.status == 'pending':
        db.session.delete(booking)
        db.session.commit()
        flash('Booking cancelled!', 'info')
    else:
        flash('Cannot cancel this booking!', 'error')

    return redirect(url_for('user_dashboard'))

# ==================== ADMIN ROUTES ====================
@app.route('/admin/dashboard')
@admin_required
def admin_dashboard():
    total_users = User.query.filter_by(is_admin=False).count()
    total_bookings = Booking.query.count()
    total_revenue = sum(b.total for b in Booking.query.filter_by(status='approved').all())
    pending_bookings = Booking.query.filter_by(status='pending').count()

    recent_bookings = Booking.query.order_by(Booking.booking_date.desc()).limit(10).all()

    return render_template('index.html', page='admin_dashboard',
                         total_users=total_users,
                         total_bookings=total_bookings,
                         total_revenue=total_revenue,
                         pending_bookings=pending_bookings,
                         bookings=recent_bookings)

@app.route('/admin/bookings')
@admin_required
def admin_bookings():
    bookings = Booking.query.order_by(Booking.booking_date.desc()).all()
    return render_template('index.html', page='admin_bookings', bookings=bookings)

@app.route('/admin/approve/<int:bid>', methods=['POST'])
@admin_required
def admin_approve(bid):
    booking = Booking.query.get(bid)
    if booking:
        booking.status = 'approved'
        db.session.commit()
        flash('Booking approved!', 'success')
    else:
        flash('Booking not found!', 'error')

    return redirect(url_for('admin_bookings'))

@app.route('/admin/reject/<int:bid>', methods=['POST'])
@admin_required
def admin_reject(bid):
    booking = Booking.query.get(bid)
    if booking:
        booking.status = 'rejected'
        db.session.commit()
        flash('Booking rejected!', 'error')
    else:
        flash('Booking not found!', 'error')

    return redirect(url_for('admin_bookings'))

@app.route('/admin/delete-booking/<int:bid>', methods=['POST'])
@admin_required
def admin_delete_booking(bid):
    booking = Booking.query.get(bid)
    if booking:
        db.session.delete(booking)
        db.session.commit()
        flash('Booking deleted!', 'success')
    else:
        flash('Booking not found!', 'error')

    return redirect(url_for('admin_bookings'))

@app.route('/admin/users')
@admin_required
def admin_users():
    users = User.query.filter_by(is_admin=False).all()
    return render_template('index.html', page='admin_users', users=users)

@app.route('/admin/delete-user/<int:uid>', methods=['POST'])
@admin_required
def admin_delete_user(uid):
    user = User.query.get(uid)
    if user and not user.is_admin:
        # Delete user's bookings first
        Booking.query.filter(Booking.username == user.username).delete()
        db.session.commit()
        db.session.delete(user)
        db.session.commit()
        flash('User and their bookings deleted!', 'success')
    else:
        flash('Cannot delete this user!', 'error')

    return redirect(url_for('admin_users'))

@app.route('/admin/destinations', methods=['GET', 'POST'])
@admin_required
def admin_destinations():
    if request.method == 'POST':
        name = request.form.get('name', '').strip()
        description = request.form.get('description', '').strip()
        price_str = request.form.get('price', '').strip()
        icon = request.form.get('icon', 'fa-solid fa-location-dot').strip()

        if not name or not description or not price_str:
            flash('Please fill all required fields!', 'error')
            return redirect(url_for('admin_destinations'))

        try:
            price = int(price_str)
            if price < 0:
                raise ValueError
        except ValueError:
            flash('Price must be a positive number!', 'error')
            return redirect(url_for('admin_destinations'))

        new_dest = Destination(name=name, description=description, price=price, icon=icon)
        db.session.add(new_dest)
        db.session.commit()
        flash('Destination added!', 'success')
        return redirect(url_for('admin_destinations'))

    destinations = Destination.query.all()
    return render_template('index.html', page='admin_destinations', destinations=destinations)

@app.route('/admin/edit-destination/<int:did>', methods=['POST'])
@admin_required
def admin_edit_destination(did):
    dest = Destination.query.get(did)
    if dest:
        name = request.form.get('name', '').strip()
        description = request.form.get('description', '').strip()
        price_str = request.form.get('price', '').strip()
        icon = request.form.get('icon', 'fa-solid fa-location-dot').strip()

        if not name or not description or not price_str:
            flash('Please fill all required fields!', 'error')
            return redirect(url_for('admin_destinations'))

        try:
            price = int(price_str)
            if price < 0:
                raise ValueError
        except ValueError:
            flash('Price must be a positive number!', 'error')
            return redirect(url_for('admin_destinations'))

        dest.name = name
        dest.description = description
        dest.price = price
        dest.icon = icon
        db.session.commit()
        flash('Destination updated!', 'success')
    else:
        flash('Destination not found!', 'error')

    return redirect(url_for('admin_destinations'))

@app.route('/admin/toggle-destination/<int:did>', methods=['POST'])
@admin_required
def admin_toggle_destination(did):
    dest = Destination.query.get(did)
    if dest:
        dest.status = 'inactive' if dest.status == 'active' else 'active'
        db.session.commit()
        flash(f'Destination status changed to {dest.status}!', 'info')
    else:
        flash('Destination not found!', 'error')

    return redirect(url_for('admin_destinations'))

@app.errorhandler(404)
def not_found(e):
    return render_template('index.html', page='404'), 404

# ==================== INIT & RUN ====================
def init_db():
    with app.app_context():
        db.create_all()

        # First-run admin: created ONLY from environment variables.
        # Set ADMIN_PASSWORD (and optionally ADMIN_USERNAME / ADMIN_EMAIL)
        # before first start. There is no seeded default admin/password.
        admin_username = os.environ.get('ADMIN_USERNAME', 'admin')
        admin_password = os.environ.get('ADMIN_PASSWORD')
        existing_admin = User.query.filter_by(username=admin_username).first()
        if admin_password:
            if not password_is_strong(admin_password):
                raise RuntimeError(
                    'ADMIN_PASSWORD must be at least 10 characters with a letter and a digit')
            if existing_admin is None:
                db.session.add(User(
                    username=admin_username,
                    email=os.environ.get('ADMIN_EMAIL', 'admin@travel.local'),
                    password=generate_password_hash(admin_password),
                    is_admin=True))
            elif existing_admin.is_admin and check_password_hash(existing_admin.password, 'admin123'):
                # Rotate a legacy seeded default password to the env value.
                existing_admin.password = generate_password_hash(admin_password)
        elif existing_admin is None:
            print('No admin created: set ADMIN_PASSWORD before first start '
                  'to create the first admin account.')

        # Default destinations (real photos in static/images/, FA icons)
        if Destination.query.count() == 0:
            dests = [
                Destination(name='Islamabad', description='The Capital City', price=5000,
                            icon='fa-solid fa-landmark', image='islamabad.jpg'),
                Destination(name='Murree', description='Beautiful Hill Station', price=3000,
                            icon='fa-solid fa-mountain-sun', image='murree.jpg'),
                Destination(name='Lahore', description='Cultural Heart', price=4000,
                            icon='fa-solid fa-mosque', image='lahore.jpg'),
                Destination(name='Karachi', description='City of Lights', price=4500,
                            icon='fa-solid fa-umbrella-beach', image='karachi.jpg'),
                Destination(name='Hunza', description='Mountain Paradise', price=8000,
                            icon='fa-solid fa-mountain', image='hunza.jpg'),
                Destination(name='Skardu', description='Heaven on Earth', price=10000,
                            icon='fa-solid fa-snowflake', image='skardu.jpg')
            ]
            db.session.add_all(dests)

        # Default transports
        if Transport.query.count() == 0:
            transports = [
                Transport(name='Bus', price=2000, icon='fa-solid fa-bus'),
                Transport(name='Train', price=5000, icon='fa-solid fa-train'),
                Transport(name='Flight', price=15000, icon='fa-solid fa-plane'),
                Transport(name='Private Car', price=25000, icon='fa-solid fa-car')
            ]
            db.session.add_all(transports)

        # Default hotels (stars stored as a plain number, rendered as FA stars)
        if Hotel.query.count() == 0:
            hotels = [
                Hotel(name='Luxury Hotel', category='Luxury', price=10000, stars='5', icon='fa-solid fa-hotel'),
                Hotel(name='Standard Hotel', category='Standard', price=5000, stars='4', icon='fa-solid fa-building'),
                Hotel(name='Budget Hotel', category='Budget', price=2500, stars='3', icon='fa-solid fa-house'),
                Hotel(name='Guest House', category='Economy', price=1000, stars='2', icon='fa-solid fa-house-chimney')
            ]
            db.session.add_all(hotels)

        db.session.commit()
        print("Database initialized!")

if __name__ == '__main__':
    init_db()
    print("\nTravel Planner System Ready!")
    print("http://localhost:5000")
    print("Admin: created from ADMIN_USERNAME / ADMIN_PASSWORD env vars (no default)\n")
    # Debug is OFF by default; enable only with FLASK_DEBUG=1
    app.run(debug=os.environ.get('FLASK_DEBUG') == '1', port=5000)
