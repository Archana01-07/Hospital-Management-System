from flask import Flask, render_template, request, redirect, url_for, flash, session
from controller.database import db
from controller.config import Config
from controller.models import User, Department, Appointment, PatientHistory, DoctorAvailability

app = Flask(__name__)
app.config.from_object(Config)
db.init_app(app)

with app.app_context():
    db.create_all()
    
    if not User.query.filter_by(role='admin').first():
        admin_user = User(
            user_name='admin',
            email='admin@hospital.com',
            role='admin',
            first_name='Admin',
            last_name='User'
        )
        admin_user.set_password('admin123')
        db.session.add(admin_user)
    
    if not Department.query.first():
        dept1 = Department(dept_name='Cardiology', dept_description='Heart specialists')
        dept2 = Department(dept_name='Oncology', dept_description='Cancer treatment') 
        dept3 = Department(dept_name='General', dept_description='General medicine')
        db.session.add_all([dept1, dept2, dept3])
        db.session.commit()

def get_current_user():
    if 'user_id' in session:
        return User.query.get(session['user_id'])
    return None

@app.route('/')
def home():
    return render_template('index.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        email = request.form['email']
        password = request.form['password']
        
        user = User.query.filter_by(email=email).first()
        
        if user and user.check_password(password):
            if user.is_blacklisted:
                flash('Account suspended', 'error')
                return redirect('/login')
                
            session['user_id'] = user.user_id
            session['user_name'] = user.user_name
            session['role'] = user.role
            session['first_name'] = user.first_name
            session['last_name'] = user.last_name
            
            flash('Login successful', 'success')
            
            if user.role == 'admin':
                return redirect('/admin')
            elif user.role == 'doctor':
                return redirect('/doctor')
            else:
                return redirect('/patient')
        else:
            flash('Wrong email or password', 'error')
    
    return render_template('login.html')

@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        username = request.form['username']
        email = request.form['email']
        password = request.form['password']
        first_name = request.form['first_name']
        last_name = request.form['last_name']
        role = request.form['role']
        phone = request.form.get('phone', '')
        
        if User.query.filter_by(email=email).first():
            flash('Email exists', 'error')
            return redirect('/register')
        
        if User.query.filter_by(user_name=username).first():
            flash('Username taken', 'error')
            return redirect('/register')
        
        new_user = User(
            user_name=username,
            email=email,
            first_name=first_name,
            last_name=last_name,
            role=role,
            phone=phone
        )
        
        if role == 'doctor':
            new_user.specialization = request.form.get('specialization', '')
            new_user.dept_id = request.form.get('dept_id')
            new_user.experience = 0
            new_user.qualifications = 'MBBS'
        
        new_user.set_password(password)
        
        db.session.add(new_user)
        db.session.commit()
        
        flash('Account created', 'success')
        return redirect('/login')
    
    return render_template('register.html')

@app.route('/logout')
def logout():
    session.clear()
    flash('Logged out', 'info')
    return redirect('/')

@app.route('/admin')
def admin_dashboard():
    user = get_current_user()
    if not user or user.role != 'admin':
        flash('Access denied', 'error')
        return redirect('/login')
    
    search_query = request.args.get('search', '')
    
    if search_query:
        doctors = User.query.filter(
            User.role == 'doctor',
            (User.first_name.contains(search_query)) | 
            (User.last_name.contains(search_query)) |
            (User.specialization.contains(search_query))
        ).all()
        
        patients = User.query.filter(
            User.role == 'patient',
            (User.first_name.contains(search_query)) | 
            (User.last_name.contains(search_query))
        ).all()
    else:
        doctors = User.query.filter_by(role='doctor').all()
        patients = User.query.filter_by(role='patient').all()
    
    appointments = Appointment.query.all()
    departments = Department.query.all()
    
    doctor_count = len(doctors)
    patient_count = len(patients)
    appointment_count = len(appointments)
    
    return render_template('admin/dashboard.html', 
                         doctors=doctors,
                         patients=patients,
                         appointments=appointments,
                         departments=departments,
                         doctor_count=doctor_count,
                         patient_count=patient_count,
                         appointment_count=appointment_count,
                         search_query=search_query)

@app.route('/admin/add_doctor', methods=['POST'])
def add_doctor():
    user = get_current_user()
    if not user or user.role != 'admin':
        return redirect('/login')
    
    first_name = request.form['first_name']
    last_name = request.form['last_name']
    email = request.form['email']
    specialization = request.form['specialization']
    experience = request.form['experience']
    qualifications = request.form['qualifications']
    phone = request.form['phone']
    dept_id = request.form['dept_id']
    
    username = email.split('@')[0]
    
    new_doctor = User(
        user_name=username,
        email=email,
        first_name=first_name,
        last_name=last_name,
        role='doctor',
        specialization=specialization,
        experience=experience,
        qualifications=qualifications,
        phone=phone,
        dept_id=dept_id
    )
    new_doctor.set_password('doctor123')
    
    db.session.add(new_doctor)
    db.session.commit()
    
    flash('Doctor added', 'success')
    return redirect('/admin')

@app.route('/admin/edit_user/<int:user_id>', methods=['GET', 'POST'])
def edit_user(user_id):
    user = get_current_user()
    if not user or user.role != 'admin':
        return redirect('/login')
    
    user_to_edit = User.query.get(user_id)
    departments = Department.query.all()
    
    if not user_to_edit:
        flash('User not found', 'error')
        return redirect('/admin')
    
    if request.method == 'POST':
        user_to_edit.first_name = request.form['first_name']
        user_to_edit.last_name = request.form['last_name']
        user_to_edit.email = request.form['email']
        user_to_edit.phone = request.form['phone']
        
        if user_to_edit.role == 'doctor':
            user_to_edit.specialization = request.form['specialization']
            user_to_edit.experience = request.form['experience']
            user_to_edit.qualifications = request.form['qualifications']
            user_to_edit.dept_id = request.form['dept_id']
        
        db.session.commit()
        flash('User updated', 'success')
        return redirect('/admin')
    
    return render_template('admin/edit_user.html', 
                         user_to_edit=user_to_edit,
                         departments=departments)

@app.route('/admin/delete_user/<int:user_id>')
def delete_user(user_id):
    user = get_current_user()
    if not user or user.role != 'admin':
        return redirect('/login')
    
    user_to_delete = User.query.get(user_id)
    if user_to_delete:
        db.session.delete(user_to_delete)
        db.session.commit()
        flash('User deleted', 'success')
    else:
        flash('User not found', 'error')
    
    return redirect('/admin')

@app.route('/admin/toggle_blacklist/<int:user_id>')
def toggle_blacklist(user_id):
    user = get_current_user()
    if not user or user.role != 'admin':
        return redirect('/login')
    
    user_to_toggle = User.query.get(user_id)
    if user_to_toggle:
        user_to_toggle.is_blacklisted = not user_to_toggle.is_blacklisted
        db.session.commit()
        status = 'blacklisted' if user_to_toggle.is_blacklisted else 'activated'
        flash(f'User {status}', 'success')
    else:
        flash('User not found', 'error')
    
    return redirect('/admin')

@app.route('/admin/add_department', methods=['POST'])
def add_department():
    user = get_current_user()
    if not user or user.role != 'admin':
        return redirect('/login')
    
    dept_name = request.form['dept_name']
    dept_description = request.form['dept_description']
    
    new_dept = Department(
        dept_name=dept_name,
        dept_description=dept_description
    )
    
    db.session.add(new_dept)
    db.session.commit()
    
    flash('Department added', 'success')
    return redirect('/admin')

@app.route('/admin/edit_profile', methods=['GET', 'POST'])
def edit_admin_profile():
    user = get_current_user()
    if not user or user.role != 'admin':
        return redirect('/login')
    
    if request.method == 'POST':
        user.first_name = request.form['first_name']
        user.last_name = request.form['last_name']
        user.phone = request.form['phone']
        user.email = request.form['email']
        
        db.session.commit()
        flash('Profile updated', 'success')
        return redirect('/admin')
    
    return render_template('admin/edit_profile.html', user=user)

@app.route('/patient')
def patient_dashboard():
    user = get_current_user()
    if not user or user.role != 'patient':
        flash('Access denied', 'error')
        return redirect('/login')
    
    appointments = Appointment.query.filter_by(patient_id=user.user_id).all()
    departments = Department.query.all()
    doctors = User.query.filter_by(role='doctor').all()
    history = PatientHistory.query.filter_by(patient_id=user.user_id).all()
    
    return render_template('patient/dashboard.html', 
                         appointments=appointments,
                         departments=departments,
                         doctors=doctors,
                         history=history,
                         user=user)

@app.route('/patient/edit_profile', methods=['GET', 'POST'])
def edit_patient_profile():
    user = get_current_user()
    if not user or user.role != 'patient':
        return redirect('/login')
    
    if request.method == 'POST':
        user.first_name = request.form['first_name']
        user.last_name = request.form['last_name']
        user.phone = request.form['phone']
        user.email = request.form['email']
        
        db.session.commit()
        flash('Profile updated', 'success')
        return redirect('/patient')
    
    return render_template('patient/edit_profile.html', user=user)

@app.route('/patient/department/<int:dept_id>')
def view_department(dept_id):
    user = get_current_user()
    if not user or user.role != 'patient':
        return redirect('/login')
    
    department = Department.query.get(dept_id)
    doctors = User.query.filter_by(role='doctor', dept_id=dept_id).all()
    
    if not department:
        flash('Department not found', 'error')
        return redirect('/patient')
    
    return render_template('patient/department_detail.html', 
                         department=department, 
                         doctors=doctors)

@app.route('/patient/doctor/<int:doctor_id>')
def view_doctor(doctor_id):
    user = get_current_user()
    if not user or user.role != 'patient':
        return redirect('/login')
    
    doctor = User.query.get(doctor_id)
    availability = DoctorAvailability.query.filter_by(doctor_id=doctor_id).all()
    department = Department.query.get(doctor.dept_id) if doctor and doctor.dept_id else None
    
    if not doctor:
        flash('Doctor not found', 'error')
        return redirect('/patient')
    
    return render_template('patient/doctor_detail.html', 
                         doctor=doctor, 
                         availability=availability,
                         department=department)

@app.route('/patient/book_appointment', methods=['POST'])
def book_appointment():
    user = get_current_user()
    if not user or user.role != 'patient':
        return redirect('/login')
    
    doctor_id = request.form['doctor_id']
    date = request.form['date']
    time = request.form['time']
    
    new_appointment = Appointment(
        patient_id=user.user_id,
        doctor_id=doctor_id,
        date=date,
        time=time,
        status='Booked'
    )
    
    db.session.add(new_appointment)
    db.session.commit()
    
    flash('Appointment booked', 'success')
    return redirect('/patient')

@app.route('/patient/cancel_appointment/<int:app_id>')
def cancel_appointment(app_id):
    user = get_current_user()
    if not user or user.role != 'patient':
        return redirect('/login')
    
    appointment = Appointment.query.get(app_id)
    if appointment and appointment.patient_id == user.user_id:
        db.session.delete(appointment)
        db.session.commit()
        flash('Appointment cancelled', 'success')
    else:
        flash('Appointment not found', 'error')
    
    return redirect('/patient')

@app.route('/doctor')
def doctor_dashboard():
    user = get_current_user()
    if not user or user.role != 'doctor':
        flash('Access denied', 'error')
        return redirect('/login')
    
    appointments = Appointment.query.filter_by(doctor_id=user.user_id).all()
    
    assigned_patients = []
    for app in appointments:
        patient = User.query.get(app.patient_id)
        if patient and patient not in assigned_patients:
            assigned_patients.append(patient)
    
    return render_template('doctor/dashboard.html', 
                         appointments=appointments,
                         patients=assigned_patients,
                         user=user)

@app.route('/doctor/edit_profile', methods=['GET', 'POST'])
def edit_doctor_profile():
    user = get_current_user()
    if not user or user.role != 'doctor':
        return redirect('/login')
    
    departments = Department.query.all()
    
    if request.method == 'POST':
        user.first_name = request.form['first_name']
        user.last_name = request.form['last_name']
        user.phone = request.form['phone']
        user.email = request.form['email']
        user.specialization = request.form['specialization']
        user.experience = request.form['experience']
        user.qualifications = request.form['qualifications']
        user.dept_id = request.form['dept_id']
        
        db.session.commit()
        flash('Profile updated', 'success')
        return redirect('/doctor')
    
    return render_template('doctor/edit_profile.html', 
                         user=user, 
                         departments=departments)

@app.route('/doctor/availability', methods=['GET', 'POST'])
def doctor_availability():
    user = get_current_user()
    if not user or user.role != 'doctor':
        return redirect('/login')
    
    if request.method == 'POST':
        date = request.form['date']
        morning_slot = request.form['morning_slot']
        evening_slot = request.form['evening_slot']
        
        new_availability = DoctorAvailability(
            doctor_id=user.user_id,
            date=date,
            morning_slot=morning_slot,
            evening_slot=evening_slot
        )
        
        db.session.add(new_availability)
        db.session.commit()
        flash('Availability added', 'success')
        return redirect('/doctor/availability')
    
    availability_slots = DoctorAvailability.query.filter_by(doctor_id=user.user_id).all()
    return render_template('doctor/availability.html', 
                         availability_slots=availability_slots,
                         user=user)

@app.route('/doctor/schedule')
def doctor_schedule():
    user = get_current_user()
    if not user or user.role != 'doctor':
        return redirect('/login')
    
    availability_slots = DoctorAvailability.query.filter_by(doctor_id=user.user_id).all()
    appointments = Appointment.query.filter_by(doctor_id=user.user_id).all()
    
    assigned_patients = []
    for app in appointments:
        patient = User.query.get(app.patient_id)
        if patient and patient not in assigned_patients:
            assigned_patients.append(patient)
    
    return render_template('doctor/schedule.html', 
                         availability_slots=availability_slots,
                         appointments=appointments,
                         patients=assigned_patients,
                         user=user)

@app.route('/doctor/complete_appointment/<int:app_id>')
def complete_appointment(app_id):
    user = get_current_user()
    if not user or user.role != 'doctor':
        return redirect('/login')
    
    appointment = Appointment.query.get(app_id)
    if appointment and appointment.doctor_id == user.user_id:
        appointment.status = 'Completed'
        db.session.commit()
        flash('Appointment completed', 'success')
    else:
        flash('Appointment not found', 'error')
    
    return redirect('/doctor')

@app.route('/doctor/update_history/<int:patient_id>', methods=['GET', 'POST'])
def update_patient_history(patient_id):
    user = get_current_user()
    if not user or user.role != 'doctor':
        return redirect('/login')
    
    patient = User.query.get(patient_id)
    if not patient:
        flash('Patient not found', 'error')
        return redirect('/doctor')
    
    if request.method == 'POST':
        visit_type = request.form['visit_type']
        tests_done = request.form['tests_done']
        diagnosis = request.form['diagnosis']
        prescription = request.form['prescription']
        medicines = request.form['medicines']
        
        new_history = PatientHistory(
            patient_id=patient_id,
            doctor_id=user.user_id,
            visit_type=visit_type,
            tests_done=tests_done,
            diagnosis=diagnosis,
            prescription=prescription,
            medicines=medicines
        )
        
        db.session.add(new_history)
        db.session.commit()
        
        flash('History updated', 'success')
        return redirect('/doctor')
    
    patient_history = PatientHistory.query.filter_by(patient_id=patient_id).all()
    return render_template('doctor/update_history.html', 
                         patient=patient, 
                         history=patient_history,
                         user=user)

@app.route('/doctor/view_history/<int:patient_id>')
def view_patient_history(patient_id):
    user = get_current_user()
    if not user or user.role != 'doctor':
        return redirect('/login')
    
    patient = User.query.get(patient_id)
    patient_history = PatientHistory.query.filter_by(patient_id=patient_id).all()
    
    if not patient:
        flash('Patient not found', 'error')
        return redirect('/doctor')
    
    return render_template('doctor/view_history.html', 
                         patient=patient, 
                         history=patient_history,
                         user=user)

if __name__ == "__main__":
    app.run(debug=True)