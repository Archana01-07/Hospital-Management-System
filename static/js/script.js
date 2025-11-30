document.addEventListener('DOMContentLoaded', function() {
    console.log('Hospital Management System loaded');
    
    setTimeout(function() {
        const alerts = document.querySelectorAll('.alert');
        alerts.forEach(function(alert) {
            const bsAlert = new bootstrap.Alert(alert);
            bsAlert.close();
        });
    }, 5000);
    
    toggleDoctorFields();
    setMinDateForAppointment();
    initializeTimeSlots();
    
    const forms = ['loginForm', 'registerForm', 'appointmentForm'];
    forms.forEach(function(formId) {
        validateForm(formId);
    });
    
    const phoneInputs = document.querySelectorAll('input[name="phone"]');
    phoneInputs.forEach(function(input) {
        input.addEventListener('input', function() {
            formatPhoneNumber(this);
        });
    });
});

function confirmAction(message) {
    return confirm(message || 'Are you sure?');
}

function validateForm(formId) {
    const form = document.getElementById(formId);
    if (form) {
        form.addEventListener('submit', function(event) {
            const requiredFields = form.querySelectorAll('[required]');
            let isValid = true;
            
            requiredFields.forEach(function(field) {
                if (!field.value.trim()) {
                    isValid = false;
                    field.classList.add('is-invalid');
                } else {
                    field.classList.remove('is-invalid');
                }
            });
            
            if (!isValid) {
                event.preventDefault();
                alert('Please fill all required fields.');
            }
        });
    }
}

function formatPhoneNumber(input) {
    const phoneNumber = input.value.replace(/\D/g, '');
    if (phoneNumber.length <= 10) {
        input.value = phoneNumber;
    } else {
        input.value = phoneNumber.substring(0, 10);
    }
}

function setMinDateForAppointment() {
    const today = new Date();
    const tomorrow = new Date(today);
    tomorrow.setDate(tomorrow.getDate() + 1);
    
    const yyyy = tomorrow.getFullYear();
    const mm = String(tomorrow.getMonth() + 1).padStart(2, '0');
    const dd = String(tomorrow.getDate()).padStart(2, '0');
    
    const minDate = yyyy + '-' + mm + '-' + dd;
    
    const dateInputs = document.querySelectorAll('input[type="date"]');
    dateInputs.forEach(function(input) {
        input.min = minDate;
    });
}

function initializeTimeSlots() {
    const timeInputs = document.querySelectorAll('input[type="time"]');
    timeInputs.forEach(function(input) {
        input.addEventListener('change', function() {
            const selectedTime = this.value;
            const hours = parseInt(selectedTime.split(':')[0]);
            
            if (hours < 8 || hours > 20) {
                alert('Please select time between 8:00 AM and 8:00 PM');
                this.value = '';
            }
        });
    });
}

function toggleDoctorFields() {
    const roleSelect = document.querySelector('select[name="role"]');
    const doctorFields = document.getElementById('doctorFields');
    const departmentFields = document.getElementById('departmentFields');
    
    if (roleSelect && doctorFields && departmentFields) {
        roleSelect.addEventListener('change', function() {
            if (this.value === 'doctor') {
                doctorFields.style.display = 'block';
                departmentFields.style.display = 'block';
            } else {
                doctorFields.style.display = 'none';
                departmentFields.style.display = 'none';
            }
        });
        
        if (roleSelect.value === 'doctor') {
            doctorFields.style.display = 'block';
            departmentFields.style.display = 'block';
        }
    }
}