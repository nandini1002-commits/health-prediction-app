from flask import Flask, render_template, request, redirect
import sqlite3
from datetime import date

app = Flask(__name__)

# Database Creation
def init_db():
    conn = sqlite3.connect('database.db')
    cur = conn.cursor()

    cur.execute('''
    CREATE TABLE IF NOT EXISTS patients(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        full_name TEXT,
        dob TEXT,
        email TEXT,
        glucose REAL,
        haemoglobin REAL,
        cholesterol REAL,
        remarks TEXT
    )
    ''')

    conn.commit()
    conn.close()

init_db()

# Health Prediction Function
def predict_health(glucose, haemoglobin, cholesterol):

    if glucose > 140:
        return "High Diabetes Risk"

    elif cholesterol > 240:
        return "High Cholesterol Risk"

    elif haemoglobin < 12:
        return "Possible Anemia"

    else:
        return "Healthy"


# Home Page
@app.route('/')
def index():

    conn = sqlite3.connect('database.db')
    cur = conn.cursor()

    cur.execute("SELECT * FROM patients")
    patients = cur.fetchall()

    total_patients = len(patients)

    conn.close()

    return render_template(
        'index.html',
        patients=patients,
        total_patients=total_patients
    )


# Add Patient
@app.route('/add', methods=['GET', 'POST'])
def add_patient():

    if request.method == 'POST':

        name = request.form['full_name']
        dob = request.form['dob']
        email = request.form['email']

        if dob > str(date.today()):
            return "DOB cannot be a future date"

        if '@' not in email:
            return "Invalid Email"

        glucose = float(request.form['glucose'])
        haemoglobin = float(request.form['haemoglobin'])
        cholesterol = float(request.form['cholesterol'])

        remarks = predict_health(
            glucose,
            haemoglobin,
            cholesterol
        )

        conn = sqlite3.connect('database.db')
        cur = conn.cursor()

        cur.execute('''
        INSERT INTO patients
        (full_name, dob, email,
         glucose, haemoglobin,
         cholesterol, remarks)

        VALUES (?, ?, ?, ?, ?, ?, ?)
        ''',
        (
            name,
            dob,
            email,
            glucose,
            haemoglobin,
            cholesterol,
            remarks
        ))

        conn.commit()
        conn.close()

        return redirect('/')

    return render_template('add_patient.html')


# Delete Patient
@app.route('/delete/<int:id>')
def delete(id):

    conn = sqlite3.connect('database.db')
    cur = conn.cursor()

    cur.execute(
        "DELETE FROM patients WHERE id=?",
        (id,)
    )

    conn.commit()
    conn.close()

    return redirect('/')


# Edit Patient
@app.route('/edit/<int:id>', methods=['GET', 'POST'])
def edit(id):

    conn = sqlite3.connect('database.db')
    cur = conn.cursor()

    if request.method == 'POST':

        name = request.form['full_name']
        dob = request.form['dob']
        email = request.form['email']

        glucose = float(request.form['glucose'])
        haemoglobin = float(request.form['haemoglobin'])
        cholesterol = float(request.form['cholesterol'])

        remarks = predict_health(
            glucose,
            haemoglobin,
            cholesterol
        )

        cur.execute('''
        UPDATE patients
        SET full_name=?,
            dob=?,
            email=?,
            glucose=?,
            haemoglobin=?,
            cholesterol=?,
            remarks=?
        WHERE id=?
        ''',
        (
            name,
            dob,
            email,
            glucose,
            haemoglobin,
            cholesterol,
            remarks,
            id
        ))

        conn.commit()
        conn.close()

        return redirect('/')

    cur.execute(
        "SELECT * FROM patients WHERE id=?",
        (id,)
    )

    patient = cur.fetchone()
    conn.close()

    return render_template(
        'edit_patient.html',
        patient=patient
    )


if __name__ == "__main__":
    app.run(debug=True)