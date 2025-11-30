from controller.database import db
from datetime import datetime
from werkzeug.security import generate_password_hash, check_password_hash

class User(db.Model):
    __tablename__ = 'Users'
    user_id = db.Column(db.Integer, primary_key=True)
    dept_id = db.Column(db.Integer, db.ForeignKey('Departments.dept_id'))
    user_name = db.Column(db.String(150), unique=True, nullable=False)
    email = db.Column(db.String(150), unique=True, nullable=False)
    password_hash = db.Column(db.String(255), nullable=False)
    role = db.Column(db.String(150), nullable=False)
    first_name = db.Column(db.String(100))
    last_name = db.Column(db.String(100))
    phone = db.Column(db.String(20))
    specialization = db.Column(db.String(100))
    experience = db.Column(db.Integer)
    qualifications = db.Column(db.Text)
    created_time = db.Column(db.DateTime, default=datetime.utcnow)
    is_blacklisted = db.Column(db.Boolean, default=False)

    def set_password(self, password):
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        return check_password_hash(self.password_hash, password)

class Department(db.Model):
    __tablename__ = 'Departments'
    dept_id = db.Column(db.Integer, primary_key=True)
    dept_name = db.Column(db.String(150), unique=True, nullable=False)
    dept_description = db.Column(db.Text)

class Appointment(db.Model):
    __tablename__ = 'Appointments'
    app_id = db.Column(db.Integer, primary_key=True)
    patient_id = db.Column(db.Integer, db.ForeignKey('Users.user_id'))
    doctor_id = db.Column(db.Integer, db.ForeignKey('Users.user_id'))
    date = db.Column(db.String(20))
    time = db.Column(db.String(20))
    status = db.Column(db.String(50), default='Booked')

class PatientHistory(db.Model):
    __tablename__ = 'PatientHistory'
    history_id = db.Column(db.Integer, primary_key=True)
    patient_id = db.Column(db.Integer, db.ForeignKey('Users.user_id'))
    doctor_id = db.Column(db.Integer, db.ForeignKey('Users.user_id'))
    visit_type = db.Column(db.String(100))
    tests_done = db.Column(db.String(200))
    diagnosis = db.Column(db.Text)
    prescription = db.Column(db.Text)
    medicines = db.Column(db.Text)
    created_time = db.Column(db.DateTime, default=datetime.utcnow)

class DoctorAvailability(db.Model):
    __tablename__ = 'DoctorAvailability'
    avail_id = db.Column(db.Integer, primary_key=True)
    doctor_id = db.Column(db.Integer, db.ForeignKey('Users.user_id'))
    date = db.Column(db.String(20))
    morning_slot = db.Column(db.String(50))
    evening_slot = db.Column(db.String(50))