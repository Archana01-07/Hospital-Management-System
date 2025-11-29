from controller.database import db
from datetime import datetime

class User(db.Model):
    __tablename__ = 'Users'
    user_id = db.Column(db.Integer, primary_key=True)
    dept_id = db.Column(db.Integer, db.ForeignKey('Departments.dept_id'),nullable = True)
    user_name = db.Column(db.String(150),unique=True, nullable=False)
    email = db.Column(db.String(150),unique=True, nullable=False)
    password = db.Column(db.String(150), nullable=False)
    role = db.Column(db.String(150), nullable=False)
    created_time = db.Column(db.DateTime, default = datetime.utcnow)

    dept = db.relationship("Department", back_populates = "doctors")
    patient_his = db.relationship("PatientHistory", back_populates="patient", foreign_keys="PatientHistory.patient_id")
    doc_his = db.relationship("PatientHistory", back_populates="doctor", foreign_keys="PatientHistory.doctor_id")

    ap_pat= db.relationship("Appointment", back_populates="patient", foreign_keys="Appointment.patient_id")
    ap_doc = db.relationship("Appointment", back_populates="doctor", foreign_keys="Appointment.doctor_id")

    avail = db.relationship("DoctorAvailability", back_populates="doctor")


class Department(db.Model):
    __tablename__ = 'Departments'
    dept_id = db.Column(db.Integer, primary_key=True)
    dept_name = db.Column(db.String(150),unique=True, nullable=False)
    dept_description = db.Column(db.Text, nullable=True)

    doctors = db.relationship("User",back_populates = "dept")

class Appointment(db.Model):
    __tablename__ = 'Appointment'
    app_id = db.Column(db.Integer, primary=True)
    time = db.Column(db.String(20))
    date = db.Column(db.String(20))
    status = db.Column(db.String(50),default='Booked')
    pid = db.Column(db.Integer, db.ForeignKey('Users.user_id'), nullable=False)
    did = db.Column(db.Integer, db.ForeignKey('Users.user_id'), nullable=False)

class Medication(db.Model):
    __tablename__ = 'Medication'

    med_id = db.Column(db.Integer, primary_key=True)
    med_name = db.Column(db.String(150), nullable=False)
    dosage_instructions = db.Column(db.String(200))

    prescriptions = db.relationship("Prescription", back_populates="medication")


class Prescription(db.Model):
    __tablename__ = 'Prescription'

    pre_id = db.Column(db.Integer, primary_key=True)

    history_id = db.Column(db.Integer, db.ForeignKey('PatientHistory.history_id'), nullable=False)
    med_id = db.Column(db.Integer, db.ForeignKey('Medication.med_id'), nullable=False)

    quantity = db.Column(db.String(50))
    dosage = db.Column(db.String(100))

    history = db.relationship("PatientHistory", back_populates="medications")
    medication = db.relationship("Medication", back_populates="prescriptions")

class PatientHistory(db.Model):
    __tablename__ = 'PatientHistory'

    history_id = db.Column(db.Integer, primary_key=True)

    patient_id = db.Column(db.Integer, db.ForeignKey('Users.user_id'), nullable=False)
    doctor_id = db.Column(db.Integer, db.ForeignKey('Users.user_id'), nullable=False)

    visit_type = db.Column(db.String(100))   
    tests_done = db.Column(db.String(200))
    diagnosis = db.Column(db.Text)
    prescription_notes = db.Column(db.Text)
    created_time = db.Column(db.DateTime, default=datetime.utcnow)

    patient = db.relationship("User", back_populates="patient_history", foreign_keys=[patient_id])
    doctor = db.relationship("User", back_populates="doctor_history", foreign_keys=[doctor_id])

    medications = db.relationship("Prescription", back_populates="history", cascade="all, delete")


class DoctorAvailability(db.Model):
    __tablename__ = 'DoctorAvailability'

    avail_id = db.Column(db.Integer, primary_key=True)
    doctor_id = db.Column(db.Integer, db.ForeignKey('Users.user_id'), nullable=False)

    date = db.Column(db.String(20), nullable=False)
    slotstart = db.Column(db.String(20), nullable=False)
    slotend = db.Column(db.String(20), nullable=False)
    available = db.Column(db.Boolean, default=True)

    doctor = db.relationship("User", back_populates="availability")