from flask import Flask, render_template, request, redirect, url_for, session, flash
import psycopg2
import psycopg2.extras
from datetime import datetime
from functools import wraps
import os

app = Flask(__name__)
app.secret_key = os.environ.get("FLASK_SECRET_KEY")

DB_CONFIG = {
    'dbname': 'trinity_db',
    'user': 'postgres',
    'password': os.environ.get("DB_PASSWORD"),
    'host': 'localhost',
    'port': 5432
}

def get_db():
    conn = psycopg2.connect(**DB_CONFIG)
    return conn

def login_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        if 'user_id' not in session:
            return redirect(url_for('login'))
        return f(*args, **kwargs)
    return decorated

def admin_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        if 'user_id' not in session:
            return redirect(url_for('login'))
        if session.get('role') not in ['secretary', 'cashier', 'member']:
            flash('Admin access required.', 'danger')
            return redirect(url_for('dashboard'))
        return f(*args, **kwargs)
    return decorated


# AUTH

@app.route('/')
def index():
    return redirect(url_for('login'))

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        email    = request.form.get('email', '').strip()
        password = request.form.get('password', '').strip()
        if not email or not password:
            flash('Please fill in all fields.', 'danger')
            return render_template('login.html')
        try:
            conn = get_db()
            cur  = conn.cursor(cursor_factory=psycopg2.extras.DictCursor)
            cur.execute("SELECT * FROM Resident WHERE email=%s AND password=%s", (email, password))
            user = cur.fetchone()
            cur.close(); conn.close()
            if user:
                session['user_id'] = user['resident_id']
                session['name']    = user['name']
                session['role']    = user['role']
                session['house_no']= user['house_no']
                return redirect(url_for('dashboard'))
            else:
                flash('Invalid credentials.', 'danger')
        except Exception as e:
            flash(f'Database error: {e}', 'danger')
    return render_template('login.html')

@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        name     = request.form.get('name', '').strip()
        email    = request.form.get('email', '').strip()
        password = request.form.get('password', '').strip()
        role     = request.form.get('role', 'resident').strip()
        house_no = request.form.get('house_no', '').strip()
        if not all([name, email, password, role, house_no]):
            flash('Please fill in all fields.', 'danger')
            return render_template('register.html')
        try:
            conn = get_db()
            cur  = conn.cursor(cursor_factory=psycopg2.extras.DictCursor)
            # ensure house exists
            cur.execute("SELECT house_no FROM House WHERE house_no=%s", (house_no,))
            if not cur.fetchone():
                flash('House number does not exist. Please contact admin.', 'danger')
                cur.close(); conn.close()
                return render_template('register.html')
            cur.execute(
                "INSERT INTO Resident (name, email, password, role, house_no) VALUES (%s,%s,%s,%s,%s)",
                (name, email, password, role, house_no)
            )
            conn.commit()
            cur.close(); conn.close()
            flash('Registration successful! Please login.', 'success')
            return redirect(url_for('login'))
        except psycopg2.errors.UniqueViolation:
            flash('Email already registered.', 'danger')
        except Exception as e:
            flash(f'Error: {e}', 'danger')
    return render_template('register.html')

@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('login'))


# DASHBOARD

@app.route('/dashboard')
@login_required
def dashboard():
    try:
        conn = get_db()
        cur  = conn.cursor(cursor_factory=psycopg2.extras.DictCursor)
        cur.execute("SELECT COUNT(*) AS cnt FROM Resident")
        total_residents = cur.fetchone()['cnt']
        cur.execute("SELECT COUNT(*) AS cnt FROM Complaint")
        total_complaints = cur.fetchone()['cnt']
        cur.execute("SELECT COUNT(*) AS cnt FROM Complaint WHERE status='Open'")
        open_complaints = cur.fetchone()['cnt']
        cur.execute("SELECT COUNT(*) AS cnt FROM Notice")
        notices_count = cur.fetchone()['cnt']
        cur.execute("SELECT COUNT(*) AS cnt FROM Maintenance WHERE status != 'Resolved'")
        active_maintenance = cur.fetchone()['cnt']
        cur.execute("""
            SELECT c.complaint_id, r.name AS resident_name, r.house_no,
                   c.issue_type, c.status, c.date_raised
            FROM Complaint c
            JOIN Resident r ON c.resident_id = r.resident_id
            ORDER BY c.date_raised DESC LIMIT 5
        """)
        recent_complaints = cur.fetchall()
        cur.execute("SELECT * FROM Notice ORDER BY date_posted DESC LIMIT 3")
        recent_notices = cur.fetchall()
        # Wing overview
        cur.execute("""
    SELECT 
        h.wing,
        COUNT(DISTINCT h.house_no) AS total,
        COUNT(DISTINCT r.house_no) AS occupied
    FROM House h
    LEFT JOIN Resident r ON h.house_no = r.house_no
    GROUP BY h.wing
    ORDER BY h.wing
""")
        wings = cur.fetchall()
        cur.close(); conn.close()
        return render_template('dashboard.html',
            total_residents=total_residents,
            total_complaints=total_complaints,
            open_complaints=open_complaints,
            notices_count=notices_count,
            active_maintenance=active_maintenance,
            recent_complaints=recent_complaints,
            recent_notices=recent_notices,
            wings=wings
        )
    except Exception as e:
        flash(f'Error loading dashboard: {e}', 'danger')
        return render_template('dashboard.html',
            total_residents=0, total_complaints=0,
            open_complaints=0, notices_count=0,
            active_maintenance=0,
            recent_complaints=[], recent_notices=[], wings=[]
        )


# RESIDENTS

@app.route('/residents')
@login_required
def residents():
    try:
        conn = get_db()
        cur  = conn.cursor(cursor_factory=psycopg2.extras.DictCursor)
        cur.execute("""
            SELECT h.house_no, h.wing,
                   COUNT(r.resident_id) AS resident_count,
                   STRING_AGG(r.name || ' (' || r.role || ')', ', ') AS members
            FROM House h
            LEFT JOIN Resident r ON h.house_no = r.house_no
            GROUP BY h.house_no, h.wing
            ORDER BY h.wing, h.house_no
        """)
        houses = cur.fetchall()
        cur.close(); conn.close()
        return render_template('residents.html', houses=houses)
    except Exception as e:
        flash(f'Error: {e}', 'danger')
        return render_template('residents.html', houses=[])

@app.route('/residents/house/<house_no>')
@login_required
def house_detail(house_no):
    try:
        conn = get_db()
        cur  = conn.cursor(cursor_factory=psycopg2.extras.DictCursor)
        cur.execute("SELECT * FROM House WHERE house_no=%s", (house_no,))
        house = cur.fetchone()
        cur.execute("SELECT * FROM Resident WHERE house_no=%s", (house_no,))
        members = cur.fetchall()
        cur.execute("SELECT * FROM Parking WHERE house_no=%s", (house_no,))
        parking = cur.fetchall()
        cur.close(); conn.close()
        return render_template('house_detail.html', house=house, members=members, parking=parking)
    except Exception as e:
        flash(f'Error: {e}', 'danger')
        return redirect(url_for('residents'))


# COMPLAINTS – RESIDENT

@app.route('/complaints')
@login_required
def complaints_resident():
    try:
        conn = get_db()
        cur  = conn.cursor(cursor_factory=psycopg2.extras.DictCursor)
        cur.execute("""
            SELECT c.*, r.name AS resident_name,
                   s.name AS staff_name
            FROM Complaint c
            JOIN Resident r ON c.resident_id = r.resident_id
            LEFT JOIN Maintenance m ON c.complaint_id = m.complaint_id
            LEFT JOIN Staff s ON m.staff_id = s.staff_id
            WHERE c.resident_id = %s
            ORDER BY c.date_raised DESC
        """, (session['user_id'],))
        complaints = cur.fetchall()
        cur.close(); conn.close()
        return render_template('complaints_resident.html', complaints=complaints)
    except Exception as e:
        flash(f'Error: {e}', 'danger')
        return render_template('complaints_resident.html', complaints=[])

@app.route('/complaints/raise', methods=['GET', 'POST'])
@login_required
def raise_complaint():
    if request.method == 'POST':
        issue_type  = request.form.get('issue_type', '').strip()
        description = request.form.get('description', '').strip()
        if not issue_type or not description:
            flash('Please fill in all fields.', 'danger')
            return render_template('raise_complaint.html')
        try:
            conn = get_db()
            cur  = conn.cursor()
            cur.execute(
                "INSERT INTO Complaint (resident_id, issue_type, description, status, date_raised) VALUES (%s,%s,%s,'Open',%s)",
                (session['user_id'], issue_type, description, datetime.now().date())
            )
            conn.commit()
            cur.close(); conn.close()
            flash('Complaint raised successfully!', 'success')
            return redirect(url_for('complaints_resident'))
        except Exception as e:
            flash(f'Error: {e}', 'danger')
    return render_template('raise_complaint.html')


# COMPLAINTS – ADMIN

@app.route('/admin/complaints')
@admin_required
def complaints_admin():
    status_filter = request.args.get('status', 'All')
    try:
        conn = get_db()
        cur  = conn.cursor(cursor_factory=psycopg2.extras.DictCursor)
        cur.execute("SELECT * FROM Staff ORDER BY name")
        staff_list = cur.fetchall()
        query = """
            SELECT c.complaint_id, r.name AS resident_name, r.house_no,
                   c.issue_type, c.description, c.status, c.date_raised,
                   s.name AS staff_name, m.maintenance_id, m.status AS maint_status
            FROM Complaint c
            JOIN Resident r ON c.resident_id = r.resident_id
            LEFT JOIN Maintenance m ON c.complaint_id = m.complaint_id
            LEFT JOIN Staff s ON m.staff_id = s.staff_id
        """
        params = []
        if status_filter != 'All':
            query += " WHERE c.status = %s"
            params.append(status_filter)
        query += " ORDER BY c.date_raised DESC"
        cur.execute(query, params)
        complaints = cur.fetchall()
        cur.close(); conn.close()
        return render_template('complaints_admin.html',
            complaints=complaints, staff_list=staff_list, status_filter=status_filter)
    except Exception as e:
        flash(f'Error: {e}', 'danger')
        return render_template('complaints_admin.html', complaints=[], staff_list=[], status_filter='All')

@app.route('/complaints/assign/<int:complaint_id>', methods=['POST'])
@admin_required
def assign_staff(complaint_id):
    staff_id = request.form.get('staff_id', '').strip()
    if not staff_id:
        flash('Please select a staff member.', 'danger')
        return redirect(url_for('complaints_admin'))
    try:
        staff_id = int(staff_id)
    except ValueError:
        flash('Invalid staff selection.', 'danger')
        return redirect(url_for('complaints_admin'))
    try:
        conn = get_db()
        cur  = conn.cursor(cursor_factory=psycopg2.extras.DictCursor)
        # Check if maintenance record exists
        cur.execute("SELECT maintenance_id FROM Maintenance WHERE complaint_id=%s", (complaint_id,))
        existing = cur.fetchone()
        if existing:
            cur.execute(
                "UPDATE Maintenance SET staff_id=%s WHERE complaint_id=%s",
                (staff_id, complaint_id)
            )
        else:
            cur.execute(
                "INSERT INTO Maintenance (complaint_id, staff_id, status) VALUES (%s,%s,'In Progress')",
                (complaint_id, staff_id)
            )
        conn.commit()
        cur.close(); conn.close()
        flash('Staff assigned successfully!', 'success')
    except Exception as e:
        flash(f'Error assigning staff: {e}', 'danger')
    return redirect(url_for('complaints_admin'))

@app.route('/complaints/update_status/<int:complaint_id>', methods=['POST'])
@admin_required
def update_complaint_status(complaint_id):
    new_status = request.form.get('status', '').strip()
    valid_statuses = ['Open', 'In Progress', 'Resolved']
    if new_status not in valid_statuses:
        flash('Invalid status.', 'danger')
        return redirect(url_for('complaints_admin'))
    try:
        conn = get_db()
        cur  = conn.cursor()
        cur.execute("UPDATE Complaint SET status=%s WHERE complaint_id=%s", (new_status, complaint_id))
        cur.execute(
            "UPDATE Maintenance SET status=%s WHERE complaint_id=%s",
            (new_status, complaint_id)
        )
        conn.commit()
        cur.close(); conn.close()
        flash('Status updated successfully!', 'success')
    except Exception as e:
        flash(f'Error: {e}', 'danger')
    return redirect(url_for('complaints_admin'))


# MAINTENANCE

@app.route('/maintenance')
@login_required
def maintenance():
    try:
        conn = get_db()
        cur  = conn.cursor(cursor_factory=psycopg2.extras.DictCursor)
        cur.execute("""
            SELECT m.maintenance_id, c.complaint_id, c.issue_type,
            r.house_no, s.name AS staff_name, s.role AS staff_role,
            s.contact, m.status
            FROM Maintenance m
            JOIN Complaint c ON m.complaint_id = c.complaint_id
            JOIN Resident r ON c.resident_id = r.resident_id
            JOIN Staff s ON m.staff_id = s.staff_id
            ORDER BY m.maintenance_id DESC
        """)
        records = cur.fetchall()
        cur.close(); conn.close()
        return render_template('maintenance.html', records=records)
    except Exception as e:
        flash(f'Error: {e}', 'danger')
        return render_template('maintenance.html', records=[])


# NOTICES

@app.route('/notices')
@login_required
def notices():
    try:
        conn = get_db()
        cur  = conn.cursor(cursor_factory=psycopg2.extras.DictCursor)
        cur.execute("SELECT * FROM Notice ORDER BY date_posted DESC")
        all_notices = cur.fetchall()
        cur.close(); conn.close()
        return render_template('notices.html', notices=all_notices)
    except Exception as e:
        flash(f'Error: {e}', 'danger')
        return render_template('notices.html', notices=[])

@app.route('/notices/add', methods=['POST'])
@admin_required
def add_notice():
    title       = request.form.get('title', '').strip()
    description = request.form.get('description', '').strip()
    if not title or not description:
        flash('Please fill in all fields.', 'danger')
        return redirect(url_for('notices'))
    try:
        conn = get_db()
        cur  = conn.cursor()
        cur.execute(
            "INSERT INTO Notice (title, description, date_posted) VALUES (%s,%s,%s)",
            (title, description, datetime.now().date())
        )
        conn.commit()
        cur.close(); conn.close()
        flash('Notice posted successfully!', 'success')
    except Exception as e:
        flash(f'Error: {e}', 'danger')
    return redirect(url_for('notices'))

@app.route('/notices/delete/<int:notice_id>', methods=['POST'])
@admin_required
def delete_notice(notice_id):
    try:
        conn = get_db()
        cur  = conn.cursor()
        cur.execute("DELETE FROM Notice WHERE notice_id=%s", (notice_id,))
        conn.commit()
        cur.close(); conn.close()
        flash('Notice deleted.', 'success')
    except Exception as e:
        flash(f'Error: {e}', 'danger')
    return redirect(url_for('notices'))


# STAFF

@app.route('/staff')
@login_required
def staff():
    try:
        conn = get_db()
        cur  = conn.cursor(cursor_factory=psycopg2.extras.DictCursor)
        cur.execute("SELECT * FROM Staff ORDER BY role, name")
        staff_list = cur.fetchall()
        cur.close(); conn.close()
        return render_template('staff.html', staff_list=staff_list)
    except Exception as e:
        flash(f'Error: {e}', 'danger')
        return render_template('staff.html', staff_list=[])

@app.route('/staff/add', methods=['POST'])
@admin_required
def add_staff():
    name    = request.form.get('name', '').strip()
    role    = request.form.get('role', '').strip()
    contact = request.form.get('contact', '').strip()
    if not all([name, role, contact]):
        flash('Please fill in all fields.', 'danger')
        return redirect(url_for('staff'))
    try:
        conn = get_db()
        cur  = conn.cursor()
        cur.execute("INSERT INTO Staff (name, role, contact) VALUES (%s,%s,%s)", (name, role, contact))
        conn.commit()
        cur.close(); conn.close()
        flash('Staff added successfully!', 'success')
    except Exception as e:
        flash(f'Error: {e}', 'danger')
    return redirect(url_for('staff'))


# PARKING

@app.route('/parking')
@login_required
def parking():
    try:
        conn = get_db()
        cur  = conn.cursor(cursor_factory=psycopg2.extras.DictCursor)
        cur.execute("""
            SELECT p.parking_id, p.slot_no, p.house_no,
                   STRING_AGG(r.name, ', ') AS residents
            FROM Parking p
            LEFT JOIN Resident r ON p.house_no = r.house_no
            GROUP BY p.parking_id, p.slot_no, p.house_no
            ORDER BY p.slot_no
        """)
        slots = cur.fetchall()
        cur.execute("SELECT house_no FROM House ORDER BY wing, house_no")
        houses = cur.fetchall()
        cur.close(); conn.close()
        return render_template('parking.html', slots=slots, houses=houses)
    except Exception as e:
        flash(f'Error: {e}', 'danger')
        return render_template('parking.html', slots=[], houses=[])

@app.route('/parking/add', methods=['POST'])
@admin_required
def add_parking():
    slot_no  = request.form.get('slot_no', '').strip()
    house_no = request.form.get('house_no', '').strip()
    if not slot_no or not house_no:
        flash('Please fill in all fields.', 'danger')
        return redirect(url_for('parking'))
    try:
        conn = get_db()
        cur  = conn.cursor()
        cur.execute("INSERT INTO Parking (slot_no, house_no) VALUES (%s,%s)", (slot_no, house_no))
        conn.commit()
        cur.close(); conn.close()
        flash('Parking slot assigned!', 'success')
    except Exception as e:
        flash(f'Error: {e}', 'danger')
    return redirect(url_for('parking'))


# DB SETUP

@app.route('/setup_db')
def setup_db():
    """Run once to create tables, trigger, and seed data."""
    try:
        conn = get_db()
        cur  = conn.cursor()
        cur.execute("""
            CREATE TABLE IF NOT EXISTS House (
                house_no VARCHAR(20) PRIMARY KEY,
                wing     VARCHAR(5)  NOT NULL
            );
            CREATE TABLE IF NOT EXISTS Resident (
                resident_id SERIAL PRIMARY KEY,
                name        VARCHAR(100) NOT NULL,
                email       VARCHAR(100) UNIQUE NOT NULL,
                password    VARCHAR(100) NOT NULL,
                role        VARCHAR(50)  NOT NULL DEFAULT 'resident',
                house_no    VARCHAR(20)  REFERENCES House(house_no)
            );
            CREATE TABLE IF NOT EXISTS Parking (
                parking_id SERIAL PRIMARY KEY,
                slot_no    VARCHAR(20) NOT NULL,
                house_no   VARCHAR(20) REFERENCES House(house_no)
            );
            CREATE TABLE IF NOT EXISTS Complaint (
                complaint_id SERIAL PRIMARY KEY,
                resident_id  INT REFERENCES Resident(resident_id),
                issue_type   VARCHAR(100) NOT NULL,
                description  TEXT,
                status       VARCHAR(30) DEFAULT 'Open',
                date_raised  DATE DEFAULT CURRENT_DATE
            );
            CREATE TABLE IF NOT EXISTS Staff (
                staff_id SERIAL PRIMARY KEY,
                name     VARCHAR(100) NOT NULL,
                role     VARCHAR(50)  NOT NULL,
                contact  VARCHAR(20)
            );
            CREATE TABLE IF NOT EXISTS Maintenance (
                maintenance_id SERIAL PRIMARY KEY,
                complaint_id   INT REFERENCES Complaint(complaint_id),
                staff_id       INT REFERENCES Staff(staff_id),
                status         VARCHAR(30) DEFAULT 'In Progress'
            );
            CREATE TABLE IF NOT EXISTS Notice (
                notice_id   SERIAL PRIMARY KEY,
                title       VARCHAR(200) NOT NULL,
                description TEXT,
                date_posted DATE DEFAULT CURRENT_DATE
            );
        """)
        # Trigger function
        cur.execute("""
            CREATE OR REPLACE FUNCTION update_complaint_on_maintenance()
            RETURNS TRIGGER AS $$
            BEGIN
                UPDATE Complaint SET status = 'In Progress'
                WHERE complaint_id = NEW.complaint_id
                  AND status = 'Open';
                RETURN NEW;
            END;
            $$ LANGUAGE plpgsql;
        """)
        cur.execute("""
            DROP TRIGGER IF EXISTS trg_maintenance_insert ON Maintenance;
            CREATE TRIGGER trg_maintenance_insert
            AFTER INSERT ON Maintenance
            FOR EACH ROW
            EXECUTE FUNCTION update_complaint_on_maintenance();
        """)
        # Seed Houses
        cur.execute("""
            INSERT INTO House (house_no, wing) VALUES
              ('A-101','A'),('A-102','A'),('A-103','A'),('A-104','A'),
              ('A-201','A'),('A-202','A'),('A-203','A'),('A-204','A'),
              ('B-101','B'),('B-102','B'),('B-103','B'),('B-104','B'),
              ('B-201','B'),('B-202','B'),('B-203','B'),('B-204','B'),
              ('C-101','C'),('C-102','C'),('C-103','C'),('C-104','C')
            ON CONFLICT DO NOTHING;
        """)
        # Seed Staff
        cur.execute("""
            INSERT INTO Staff (name, role, contact) VALUES
              ('Ramesh Kumar',  'plumber',      '9871112233'),
              ('Suresh Patel',  'electrician',  '9872223344'),
              ('Sunita Sharma', 'housekeeping', '9873334455'),
              ('Mahesh Singh',  'plumber',      '9874445566')
            ON CONFLICT DO NOTHING;
        """)
        # Seed Admin
        cur.execute("""
            INSERT INTO Resident (name, email, password, role, house_no) VALUES
              ('Admin Secretary', 'admin@trinity.com', 'admin123', 'secretary', 'A-101')
            ON CONFLICT (email) DO NOTHING;
        """)
        # Seed Notices
        cur.execute("""
            INSERT INTO Notice (title, description, date_posted) VALUES
              ('Water Supply Maintenance', 'Water supply will be closed on 25th May from 10:00 AM to 2:00 PM.', CURRENT_DATE),
              ('Society Meeting', 'Monthly society meeting on 28th May at 7:00 PM in Community Hall.', CURRENT_DATE - 2),
              ('Lift Maintenance', 'Lift will be unavailable on 30th May from 9:00 AM to 1:00 PM.', CURRENT_DATE - 4)
            ON CONFLICT DO NOTHING;
        """)
        conn.commit()
        cur.close(); conn.close()
        return "<h2>✅ Database setup complete! <a href='/login'>Go to Login</a></h2>"
    except Exception as e:
        return f"<h2>❌ Error: {e}</h2>"

if __name__ == '__main__':
    app.run(debug=True, port=5000)
