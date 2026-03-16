from flask import Flask, render_template, request, redirect, url_for
from db_connect import get_connection

app = Flask(__name__)

# ── HOME PAGE ──────────────────────────────────────────
@app.route('/')
def index():
    return render_template('index.html')

# ── CUSTOMERS ──────────────────────────────────────────
@app.route('/customers')
def customers():
    conn   = get_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute('SELECT * FROM customer')
    data   = cursor.fetchall()
    conn.close()
    return render_template('customers.html', customers=data)

@app.route('/add_customer', methods=['POST'])
def add_customer():
    conn   = get_connection()
    cursor = conn.cursor()
    cursor.execute(
        'INSERT INTO customer (customer_id, name, phone, email, address) VALUES (%d,%s, %s, %s, %s)',
        (request.form['customer_id'],request.form['name'], request.form['phone'],
         request.form['email'], request.form['address'])
    )
    conn.commit()
    conn.close()
    return redirect(url_for('customers'))

# ── EMPLOYEES ──────────────────────────────────────────
@app.route('/employees')
def employees():
    conn   = get_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute('SELECT * FROM employee')
    data   = cursor.fetchall()
    conn.close()
    return render_template('employees.html', employees=data)

@app.route('/add_employee', methods=['POST'])
def add_employee():
    conn   = get_connection()
    cursor = conn.cursor()
    cursor.execute(
        'INSERT INTO employee (employee_id,name, phone, skill) VALUES (%d, %s, %d, %s)',
        (request.form['employee_id'], request.form['name'],
         request.form['phone'], request.form['skill'])
    )
    conn.commit()
    conn.close()
    return redirect(url_for('employees'))

# ── VEHICLES ───────────────────────────────────────────
@app.route('/vehicles')
def vehicles():
    conn   = get_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute('''
        SELECT v.*, c.name 
        FROM vehicle v 
        JOIN customer c ON v.customer_id = c.customer_id
    ''')
    data = cursor.fetchall()
    cursor.execute('SELECT customer_id, name FROM customer')
    cust = cursor.fetchall()
    conn.close()
    return render_template('vehicles.html', vehicles=data, customers=cust)

@app.route('/add_vehicle', methods=['POST'])
def add_vehicle():
    conn   = get_connection()
    cursor = conn.cursor()
    cursor.execute(
        'INSERT INTO vehicle (vehicle_no, vehicle_chassis_no, brand, model, year, customer_id) VALUES (%d, %s, %s, %s, %s, %d)',
        (request.form['vehicle_no'], request.form['chassis'], request.form['brand'],
         request.form['model'],   request.form['year'], request.form['customer_id'])
    )
    conn.commit()
    conn.close()
    return redirect(url_for('vehicles'))

# ── SERVICES ───────────────────────────────────────────
@app.route('/services')
def services():
    conn   = get_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute('SELECT * FROM service')
    data   = cursor.fetchall()
    conn.close()
    return render_template('services.html', services=data)

@app.route('/add_service', methods=['POST'])
def add_service():
    conn   = get_connection()
    cursor = conn.cursor()
    cursor.execute(
        'INSERT INTO service (service_id, service_name, description, cost) VALUES (%d, %s, %f, %s)',
        (request.form['service_id'], request.form['service_name'], request.form['description'],
         request.form['cost'])
    )
    conn.commit()
    conn.close()
    return redirect(url_for('services'))

# ── SERVICE RECORDS ────────────────────────────────────
@app.route('/records')
def records():
    conn   = get_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute('''
        SELECT sr.record_id, c.name, v.brand, v.model,
               e.name AS mechanic, s.service_name,
               sr.service_date, sr.status, sr.travel_cost
        FROM service_record sr
        JOIN vehicle  v ON sr.vehicle_id  = v.vehicle_id
        JOIN customer c ON v.customer_id  = c.customer_id
        JOIN employee e ON sr.employee_id = e.employee_id
        JOIN service  s ON sr.service_id  = s.service_id
    ''')
    data = cursor.fetchall()
    conn.close()
    return render_template('records.html', records=data)

# ── PAYMENTS ───────────────────────────────────────────
@app.route('/payments')
def payments():
    conn   = get_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute('''
        SELECT p.*, c.name, s.service_name
        FROM payment p
        JOIN service_record sr ON p.record_id   = sr.record_id
        JOIN vehicle        v  ON sr.vehicle_id  = v.vehicle_id
        JOIN customer       c  ON v.customer_id  = c.customer_id
        JOIN service        s  ON sr.service_id  = s.service_id
    ''')
    data = cursor.fetchall()
    conn.close()
    return render_template('payments.html', payments=data)

if __name__ == '__main__':
    app.run(debug=True)
