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
        'INSERT INTO customer (NAME, PHONE, ADDRESS, EMAIL) VALUES (%s, %s, %s, %s)',
        (request.form['name'], request.form['phone'],
         request.form['address'], request.form['email'])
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
        'INSERT INTO employee (NAME, PHONE, SKILL) VALUES (%s, %s, %s)',
        (request.form['name'], request.form['phone'], request.form['skill'])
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
        SELECT v.*, c.NAME AS customer_name
        FROM vehicle v
        JOIN customer c ON v.CUSTOMER_ID = c.CUSTOMER_ID
    ''')
    data = cursor.fetchall()
    cursor.execute('SELECT CUSTOMER_ID, NAME FROM customer')
    cust = cursor.fetchall()
    conn.close()
    return render_template('vehicles.html', vehicles=data, customers=cust)

@app.route('/add_vehicle', methods=['POST'])
def add_vehicle():
    conn   = get_connection()
    cursor = conn.cursor()
    cursor.execute(
        'INSERT INTO vehicle (VEHICLE_CHASSIS_NO, BRAND, MODEL, YEAR, CUSTOMER_ID) VALUES (%s, %s, %s, %s, %s)',
        (request.form['chassis'], request.form['brand'],
         request.form['model'],   request.form['year'],
         request.form['customer_id'])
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
        'INSERT INTO service (SERVICE_NAME, COST, DESCRIPTION) VALUES (%s, %s, %s)',
        (request.form['service_name'], request.form['cost'],
         request.form['description'])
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
        SELECT sr.RECORD_ID, c.NAME AS customer_name,
               v.BRAND, v.MODEL, v.VEHICLE_CHASSIS_NO,
               e.NAME AS mechanic, s.SERVICE_NAME,
               sr.SERVICE_DATE, sr.STATUS, sr.TOTAL_COST,
               sr.SERVICE_ID
        FROM service_record sr
        JOIN vehicle  v ON sr.VEHICLE_NO  = v.VEHICLE_NO
        JOIN customer c ON v.CUSTOMER_ID  = c.CUSTOMER_ID
        JOIN employee e ON sr.EMPLOYEE_ID = e.EMPLOYEE_ID
        JOIN service  s ON sr.SERVICE_ID  = s.SERVICE_ID
    ''')
    records_data = cursor.fetchall()
    cursor.execute('''
        SELECT v.*, c.NAME AS customer_name 
        FROM vehicle v 
        JOIN customer c ON v.CUSTOMER_ID = c.CUSTOMER_ID
    ''')
    vehicles_data = cursor.fetchall()
    cursor.execute('SELECT * FROM employee')
    employees_data = cursor.fetchall()
    cursor.execute('SELECT * FROM service')
    services_data = cursor.fetchall()
    conn.close()
    return render_template('records.html',
                           records=records_data,
                           vehicles=vehicles_data,
                           employees=employees_data,
                           services=services_data)

@app.route('/add_record', methods=['POST'])
def add_record():
    conn   = get_connection()
    cursor = conn.cursor()
    cursor.execute(
        '''INSERT INTO service_record 
           (VEHICLE_NO, EMPLOYEE_ID, SERVICE_ID, SERVICE_DATE, STATUS, TOTAL_COST)
           VALUES (%s, %s, %s, %s, %s, %s)''',
        (request.form['vehicle_no'],  request.form['employee_id'],
         request.form['service_id'],  request.form['service_date'],
         request.form['status'],      request.form['total_cost'])
    )
    conn.commit()
    conn.close()
    return redirect(url_for('records'))

# ── PAYMENTS ───────────────────────────────────────────
@app.route('/payments')
def payments():
    conn   = get_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute('''
        SELECT p.PAYMENT_ID, p.PAYMENT_DATE, p.AMOUNT, p.PAYMENT_MODE,
               c.NAME AS customer_name, s.SERVICE_NAME,
               v.BRAND, v.MODEL
        FROM payment p
        JOIN service_record sr ON p.SERVICE_ID  = sr.SERVICE_ID
        JOIN service        s  ON p.SERVICE_ID  = s.SERVICE_ID
        JOIN vehicle        v  ON sr.VEHICLE_NO = v.VEHICLE_NO
        JOIN customer       c  ON v.CUSTOMER_ID = c.CUSTOMER_ID
    ''')
    data = cursor.fetchall()
    conn.close()
    return render_template('payments.html', payments=data)

@app.route('/add_payment/<int:record_id>')
def add_payment(record_id):
    conn   = get_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute('''
        SELECT sr.*, c.NAME AS customer_name,
               v.BRAND, v.MODEL, s.SERVICE_NAME
        FROM service_record sr
        JOIN vehicle  v ON sr.VEHICLE_NO  = v.VEHICLE_NO
        JOIN customer c ON v.CUSTOMER_ID  = c.CUSTOMER_ID
        JOIN service  s ON sr.SERVICE_ID  = s.SERVICE_ID
        WHERE sr.RECORD_ID = %s
    ''', (record_id,))
    record = cursor.fetchone()
    conn.close()
    return render_template('pay_form.html', record=record)

@app.route('/save_payment', methods=['POST'])
def save_payment():
    conn   = get_connection()
    cursor = conn.cursor()
    cursor.execute(
        '''INSERT INTO payment (PAYMENT_DATE, AMOUNT, PAYMENT_MODE, SERVICE_ID)
           VALUES (%s, %s, %s, %s)''',
        (request.form['payment_date'], request.form['amount'],
         request.form['payment_mode'], request.form['service_id'])
    )
    conn.commit()
    conn.close()
    return redirect(url_for('payments'))

@app.route('/receipt/<int:payment_id>')
def receipt(payment_id):
    conn   = get_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute('''
        SELECT p.*, c.NAME AS customer_name,
               v.BRAND, v.MODEL, v.VEHICLE_CHASSIS_NO,
               s.SERVICE_NAME, sr.SERVICE_DATE, sr.STATUS,
               e.NAME AS mechanic
        FROM payment p
        JOIN service_record sr ON p.SERVICE_ID  = sr.SERVICE_ID
        JOIN vehicle        v  ON sr.VEHICLE_NO = v.VEHICLE_NO
        JOIN customer       c  ON v.CUSTOMER_ID = c.CUSTOMER_ID
        JOIN service        s  ON p.SERVICE_ID  = s.SERVICE_ID
        JOIN employee       e  ON sr.EMPLOYEE_ID = e.EMPLOYEE_ID
        WHERE p.PAYMENT_ID = %s
    ''', (payment_id,))
    payment = cursor.fetchone()
    conn.close()
    return render_template('receipt.html', payment=payment)
if __name__ == '__main__':
    app.run(debug=True)