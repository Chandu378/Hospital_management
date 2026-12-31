from uuid import uuid4

from django.contrib import messages
from django.contrib.auth import authenticate, login as auth_login, logout
from django.core.exceptions import ValidationError
from django.core.validators import validate_email
from django.db import IntegrityError, transaction
from django.shortcuts import redirect, render
from django.utils import timezone
from django.utils.dateparse import parse_date

from hospitalapp.models import (
    Department,
    Doctor,
    Patient,
    ReceptionistProfile,
    User,
)


def login_view(request):
    if request.method == 'POST':
        user = authenticate(
            request,
            username=request.POST.get('username'),
            password=request.POST.get('password'),
        )
        if user is not None:
            auth_login(request, user)
            dashboards = {
                'PATIENT': 'patient_dashboard',
                'DOCTOR': 'doctor_dashboard',
                'ADMIN': 'admin_dashboard',
                'RECEPTIONIST': 'receptionist_dashboard',
            }
            return redirect(dashboards.get(user.role, 'login'))
        return render(request, 'accounts/login.html', {
            'error': 'Invalid username or password',
        })
    return render(request, 'accounts/login.html')


def register_data(request):
    form_data = request.POST if request.method == 'POST' else {}
    context = {
        'departments': Department.objects.all(),
        'form_data': form_data,
        'error': None,
    }
    if request.method != 'POST':
        return render(request, 'accounts/register.html', context)

    role = request.POST.get('role', '').upper()
    name = request.POST.get('name', '').strip()
    username = request.POST.get('username', '').strip()
    email = request.POST.get('email', '').strip()
    password = request.POST.get('password', '')
    confirm_password = request.POST.get('confirm_password', '')
    errors = []

    if role not in {'PATIENT', 'DOCTOR', 'RECEPTIONIST'}:
        errors.append('Select whether you are registering as a patient, doctor, or receptionist.')
    if not all((name, username, email, password, confirm_password)):
        errors.append('Complete all required account fields.')
    if email:
        try:
            validate_email(email)
        except ValidationError:
            errors.append('Enter a valid email address.')
    if password and password != confirm_password:
        errors.append('Passwords do not match.')
    if password and len(password) < 8:
        errors.append('Password must contain at least 8 characters.')
    if username and User.objects.filter(username__iexact=username).exists():
        errors.append('Username already exists.')
    if email and User.objects.filter(email__iexact=email).exists():
        errors.append('Email already exists.')

    patient_fields = {}
    doctor_fields = {}
    receptionist_fields = {}
    if role == 'PATIENT':
        dob = parse_date(request.POST.get('dob', '').strip())
        gender = request.POST.get('patient_gender', '').upper()
        blood_group = request.POST.get('blood_group', '').strip()
        contact = request.POST.get('contact', '').strip()
        address = request.POST.get('address', '').strip()
        if not dob or dob >= timezone.localdate():
            errors.append('Enter a valid date of birth in the past.')
        if gender not in dict(Patient.GENDER_CHOICES):
            errors.append('Select a valid gender.')
        if not all((blood_group, contact, address)):
            errors.append('Complete all patient information fields.')
        patient_fields = {
            'dob': dob,
            'gender': gender,
            'bg': blood_group,
            'contact': contact,
            'address': address,
        }
    elif role == 'DOCTOR':
        phone = request.POST.get('doctor_phone', '').strip()
        registration_number = request.POST.get('medical_registration_number', '').strip()
        specialization = request.POST.get('specialization', '').strip()
        qualification = request.POST.get('qualification', '').strip()
        gender = request.POST.get('doctor_gender', '').upper()
        experience_value = request.POST.get('experience', '').strip()
        joining_date = parse_date(request.POST.get('joining_date', '').strip())
        department_id = request.POST.get('department', '').strip()
        try:
            experience = int(experience_value)
            if experience < 0:
                raise ValueError
        except ValueError:
            experience = None
            errors.append('Enter a valid non-negative number of years of experience.')
        try:
            department_id = int(department_id)
        except (TypeError, ValueError):
            department_id = None
        department = Department.objects.filter(pk=department_id).first() if department_id else None
        if not all((phone, specialization, qualification)):
            errors.append('Complete all doctor information fields.')
        if not registration_number:
            errors.append('Enter your medical registration number.')
        elif Doctor.objects.filter(
            medical_registration_number__iexact=registration_number
        ).exists():
            errors.append('A doctor account already uses this medical registration number.')
        if gender not in dict(Doctor.GENDER_CHOICES):
            errors.append('Select a valid gender.')
        if joining_date is None:
            errors.append('Enter a valid joining date.')
        if department is None:
            errors.append('Select a valid department.')
        if Doctor.objects.filter(email__iexact=email).exists():
            errors.append('A doctor account already uses this email.')
        doctor_fields = {
            'phone': phone,
            'medical_registration_number': registration_number,
            'specialization': specialization,
            'qualification': qualification,
            'gender': gender,
            'experience': experience,
            'joining_date': joining_date,
            'department': department,
        }
    elif role == 'RECEPTIONIST':
        phone = request.POST.get('receptionist_phone', '').strip()
        address = request.POST.get('receptionist_address', '').strip()
        shift = request.POST.get('shift', '').upper()
        if not phone:
            errors.append('Enter a contact number for the receptionist account.')
        if not address:
            errors.append('Enter your address.')
        if shift not in dict(ReceptionistProfile.SHIFT_CHOICES):
            errors.append('Select a valid work shift.')
        receptionist_fields = {
            'phone': phone,
            'employee_id': f'REC-{uuid4().hex.upper()}',
            'address': address,
            'shift': shift,
        }

    if errors:
        context['error'] = ' '.join(errors)
        return render(request, 'accounts/register.html', context)

    try:
        with transaction.atomic():
            user = User.objects.create_user(
                username=username,
                email=email,
                password=password,
                role=role,
                phone=(
                    patient_fields.get('contact')
                    or doctor_fields.get('phone')
                    or receptionist_fields.get('phone', '')
                ),
                is_active=(role == 'PATIENT'),
            )
            if role == 'PATIENT':
                Patient.objects.create(name=name, user=user, **patient_fields)
            elif role == 'DOCTOR':
                Doctor.objects.create(
                    name=name,
                    email=email,
                    salary='0.00',
                    user=user,
                    **doctor_fields,
                )
            else:
                ReceptionistProfile.objects.create(user=user, **receptionist_fields)
    except IntegrityError:
        context['error'] = 'Registration failed. Username or email already exists.'
        return render(request, 'accounts/register.html', context)

    if role == 'PATIENT':
        messages.success(request, 'Your patient account is ready. You can now sign in.')
    else:
        messages.success(
            request,
            'Your registration was submitted. An administrator must activate your staff account before you can sign in.',
        )
    return redirect('login')


def logout_view(request):
    logout(request)
    return redirect('login')
