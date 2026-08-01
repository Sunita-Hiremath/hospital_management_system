from flask import Flask, render_template, request, redirect, url_for, flash
from flask_sqlalchemy import SQLAlchemy
from datetime import datetime

app = Flask(__name__)
app.config['SECRET_KEY'] = 'f8a3c9d2e7b14f6a9c0d3e8b7a2f1c6d'
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///example.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db = SQLAlchemy(app)


# ---------------- MODEL ----------------
class Patient(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    age = db.Column(db.Integer, nullable=False)
    gender = db.Column(db.String(10), nullable=False)
    disease = db.Column(db.String(150), nullable=False)
    contact = db.Column(db.String(15), nullable=False)
    admit_date = db.Column(db.DateTime, default=datetime.utcnow)

    def __repr__(self):
        return f"<Patient {self.name}>"


with app.app_context():
    db.create_all()


# ---------------- ROUTES (CRUD) ----------------

# READ - show all patients + form
@app.route('/')
def index():
    patients = Patient.query.order_by(Patient.admit_date.desc()).all()
    return render_template('index.html', patients=patients)


# CREATE - add new patient
@app.route('/add', methods=['POST'])
def add_patient():
    name = request.form.get('name')
    age = request.form.get('age')
    gender = request.form.get('gender')
    disease = request.form.get('disease')
    contact = request.form.get('contact')

    if not all([name, age, gender, disease, contact]):
        flash('All fields are required!', 'error')
        return redirect(url_for('index'))

    new_patient = Patient(
        name=name,
        age=age,
        gender=gender,
        disease=disease,
        contact=contact
    )
    db.session.add(new_patient)
    db.session.commit()
    flash('Patient registered successfully!', 'success')
    return redirect(url_for('index'))


# UPDATE - edit existing patient
@app.route('/update/<int:id>', methods=['POST'])
def update_patient(id):
    patient = Patient.query.get_or_404(id)
    patient.name = request.form.get('name')
    patient.age = request.form.get('age')
    patient.gender = request.form.get('gender')
    patient.disease = request.form.get('disease')
    patient.contact = request.form.get('contact')

    db.session.commit()
    flash('Patient record updated!', 'success')
    return redirect(url_for('index'))


# DELETE - remove patient
@app.route('/delete/<int:id>')
def delete_patient(id):
    patient = Patient.query.get_or_404(id)
    db.session.delete(patient)
    db.session.commit()
    flash('Patient record deleted!', 'success')
    return redirect(url_for('index'))


if __name__ == '__main__':
    app.run(debug=True)