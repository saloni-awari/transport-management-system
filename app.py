from flask import Flask, render_template, request, redirect, url_for, flash, session
import mysql.connector
from werkzeug.security import generate_password_hash, check_password_hash
import config

app = Flask(__name__)
app.secret_key = config.SECRET_KEY

# ---------------- Database Connection ----------------
def get_db():
    return mysql.connector.connect(**config.DB_CONFIG)

# ---------------- Index ----------------
@app.route('/')
def index():
    return redirect(url_for('login'))

# ---------------- Init Admin ----------------
@app.route('/init_admin')
def init_admin():
    username = "admin"
    password = "admin123"
    hashed = generate_password_hash(password)
    conn = get_db()
    cur = conn.cursor(buffered=True)
    cur.execute("INSERT INTO admin (username,password_hash) VALUES (%s,%s)", (username, hashed))
    conn.commit()
    cur.close()
    conn.close()
    return "Admin created! Username: admin, Password: admin123"

# ---------------- Login ----------------
@app.route('/login', methods=['GET','POST'])
def login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        conn = get_db()
        cur = conn.cursor(buffered=True, dictionary=True)
        cur.execute("SELECT * FROM admin WHERE username=%s", (username,))
        admin = cur.fetchone()
        cur.close()
        conn.close()
        if admin and check_password_hash(admin['password_hash'], password):
            session['username'] = username
            return redirect(url_for('dashboard'))
        else:
            flash("Invalid username or password")
    return render_template('login.html')

# ---------------- Dashboard ----------------
@app.route('/dashboard')
def dashboard():
    if 'username' not in session:
        return redirect(url_for('login'))
    conn = get_db()
    cur = conn.cursor(buffered=True, dictionary=True)
    cur.execute("SELECT COUNT(*) AS total FROM vehicle")
    total_vehicle = cur.fetchone()['total']
    cur.execute("SELECT COUNT(*) AS total FROM driver")
    total_driver = cur.fetchone()['total']
    cur.execute("SELECT COUNT(*) AS total FROM booking")
    total_booking = cur.fetchone()['total']
    cur.close()
    conn.close()
    return render_template('dashboard.html',
                           total_vehicle=total_vehicle,
                           total_driver=total_driver,
                           total_booking=total_booking)

# ---------------- Vehicles ----------------
@app.route('/vehicles')
def vehicles():
    conn = get_db()
    cur = conn.cursor(buffered=True, dictionary=True)
    cur.execute("SELECT * FROM vehicle")
    data = cur.fetchall()
    cur.close()
    conn.close()
    return render_template('vehicles.html', vehicles=data)

@app.route('/add_vehicle', methods=['GET','POST'])
def add_vehicle():
    if request.method == 'POST':
        reg = request.form['reg_no']       # matches DB column
        model = request.form['model']
        cap = request.form['capacity']
        status = request.form['status']
        conn = get_db()
        cur = conn.cursor(buffered=True)
        cur.execute("INSERT INTO vehicle (reg_no, model, capacity, status) VALUES (%s,%s,%s,%s)",
                    (reg, model, cap, status))
        conn.commit()
        cur.close()
        conn.close()
        flash("Vehicle added successfully!")
        return redirect(url_for('vehicles'))
    return render_template('add_vehicle.html')

# ---------------- Drivers ----------------
@app.route('/drivers')
def drivers():
    conn = get_db()
    cur = conn.cursor(buffered=True, dictionary=True)
    cur.execute("SELECT * FROM driver")
    data = cur.fetchall()
    cur.close()
    conn.close()
    return render_template('drivers.html', drivers=data)

@app.route('/add_driver', methods=['GET','POST'])
def add_driver():
    if request.method == 'POST':
        name = request.form['name']
        phone = request.form['phone']
        lic = request.form['license_no']
        conn = get_db()
        cur = conn.cursor(buffered=True)
        cur.execute("INSERT INTO driver (name, phone, license_no) VALUES (%s,%s,%s)", (name, phone, lic))
        conn.commit()
        cur.close()
        conn.close()
        flash("Driver added successfully!")
        return redirect(url_for('drivers'))
    return render_template('add_driver.html')

# ---------------- Bookings ----------------
@app.route('/bookings')
def bookings():
    conn = get_db()
    cur = conn.cursor(buffered=True, dictionary=True)
    cur.execute("""
        SELECT b.id, b.customer_name, b.customer_phone, v.reg_no AS vehicle, d.name AS driver, b.trip_date, b.fare
        FROM booking b
        LEFT JOIN vehicle v ON b.vehicle_id = v.id
        LEFT JOIN driver d ON b.driver_id = d.id
    """)
    data = cur.fetchall()
    cur.close()
    conn.close()
    return render_template('bookings.html', bookings=data)

@app.route('/add_booking', methods=['GET','POST'])
def add_booking():
    conn = get_db()
    cur = conn.cursor(buffered=True, dictionary=True)
    # Fetch available vehicles and all drivers
    cur.execute("SELECT id, reg_no FROM vehicle WHERE status='Available'")
    vehicles = cur.fetchall()
    cur.execute("SELECT id, name FROM driver")
    drivers = cur.fetchall()

    if request.method == 'POST':
        customer_name = request.form['customer_name']
        customer_phone = request.form['customer_phone']
        vehicle_id = request.form['vehicle_id']
        driver_id = request.form['driver_id']
        trip_date = request.form['trip_date']
        fare = request.form['fare']

        cur.execute("""
            INSERT INTO booking (customer_name, customer_phone, vehicle_id, driver_id, trip_date, fare)
            VALUES (%s, %s, %s, %s, %s, %s)
        """, (customer_name, customer_phone, vehicle_id, driver_id, trip_date, fare))

        # Mark the vehicle as booked
        cur.execute("UPDATE vehicle SET status='Booked' WHERE id=%s", (vehicle_id,))
        conn.commit()
        cur.close()
        conn.close()
        flash("Booking added successfully!")
        return redirect(url_for('bookings'))

    cur.close()
    conn.close()
    return render_template('add_booking.html', vehicles=vehicles, drivers=drivers)

# ---------------- Logout ----------------
@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('login'))

if __name__ == "__main__":
    app.run(debug=True)
