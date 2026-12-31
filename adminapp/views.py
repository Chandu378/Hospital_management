from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db import IntegrityError, transaction
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone

from hospitalapp.access import require_role
from hospitalapp.models import (
    Appointment,
    Department,
    Doctor,
    Patient,
    ReceptionistProfile,
    User,
)


@login_required
def dashboard(request):
    denied = require_role(request, 'ADMIN')
    if denied:
        return denied
    today = timezone.localdate()
    context = {
        'total_doctors': Doctor.objects.count(),
        'total_patients': Patient.objects.count(),
        'total_receptionists': User.objects.filter(role='RECEPTIONIST').count(),
        'total_appointments': Appointment.objects.count(),
        'today_appointments': Appointment.objects.filter(
            appoint_date=today
        ).select_related('patient', 'doctor').order_by('appoint_time'),
        'today': today,
    }
    return render(request, 'adminapp/admin_dashboard.html', context)


@login_required
def doctor_list(request):
    denied = require_role(request, 'ADMIN')
    if denied:
        return denied
    doctors = Doctor.objects.select_related('department', 'user').order_by('name')
    return render(request, 'adminapp/doctor_list.html', {'doctors': doctors})


@login_required
def doctor_add(request):
    denied = require_role(request, 'ADMIN')
    if denied:
        return denied
    departments = Department.objects.all()
    if request.method == 'POST':
        name = request.POST.get('name')
        username = request.POST.get('username')
        email = request.POST.get('email')
        password = request.POST.get('password')
        contact = request.POST.get('contact')
        registration_number = request.POST.get('medical_registration_number', '').strip()
        salary = request.POST.get('salary')
        specialization = request.POST.get('specialization')
        qualification = request.POST.get('qualification')
        experience = request.POST.get('experience')
        joining_date = request.POST.get('joining_date')
        department_id = request.POST.get('department')
        gender = request.POST.get('gender')

        if not registration_number:
            messages.error(request, 'Medical registration number is required.')
        elif Doctor.objects.filter(
            medical_registration_number__iexact=registration_number
        ).exists():
            messages.error(request, 'Medical registration number already exists.')
        else:
            try:
                with transaction.atomic():
                    department = Department.objects.get(id=department_id)
                    user = User.objects.create_user(
                        username=username,
                        email=email,
                        password=password,
                        role='DOCTOR',
                        phone=contact,
                    )
                    Doctor.objects.create(
                        name=name,
                        email=email,
                        salary=salary,
                        specialization=specialization,
                        medical_registration_number=registration_number,
                        qualification=qualification,
                        experience=experience,
                        phone=contact,
                        joining_date=joining_date,
                        user=user,
                        department=department,
                        gender=gender,
                    )
                messages.success(request, 'Doctor added successfully!')
                return redirect('doctor_list')
            except Department.DoesNotExist:
                messages.error(request, 'Please select a valid department.')
            except IntegrityError:
                messages.error(request, 'Username or email already exists.')
    return render(request, 'adminapp/doctor_add.html', {'departments': departments})


@login_required
def doctor_edit(request, doctor_id):
    denied = require_role(request, 'ADMIN')
    if denied:
        return denied
    doctor = get_object_or_404(Doctor, id=doctor_id)
    if request.method == 'POST':
        registration_number = request.POST.get('medical_registration_number', '').strip()
        duplicate_number = Doctor.objects.exclude(id=doctor.id).filter(
            medical_registration_number__iexact=registration_number
        ).exists()
        if duplicate_number:
            messages.error(request, 'Medical registration number already exists.')
            return render(request, 'adminapp/doctor_edit.html', {
                'doctor': doctor,
                'departments': Department.objects.all(),
            })
        for field in (
            'name', 'email', 'salary', 'specialization', 'qualification',
            'experience', 'phone', 'gender', 'joining_date',
        ):
            setattr(doctor, field, request.POST.get(field))
        doctor.medical_registration_number = registration_number or None
        doctor.department = get_object_or_404(
            Department,
            id=request.POST.get('department'),
        )
        doctor.save()
        doctor.user.email = doctor.email
        doctor.user.phone = doctor.phone
        doctor.user.save()
        messages.success(request, 'Doctor updated successfully.')
        return redirect('doctor_list')
    return render(request, 'adminapp/doctor_edit.html', {
        'doctor': doctor,
        'departments': Department.objects.all(),
    })


@login_required
def doctor_delete(request, doctor_id):
    denied = require_role(request, 'ADMIN')
    if denied:
        return denied
    doctor = get_object_or_404(Doctor, id=doctor_id)
    if request.method == 'POST':
        doctor.user.delete()
        messages.success(request, 'Doctor deleted successfully.')
        return redirect('doctor_list')
    return render(request, 'adminapp/confirm_delete.html', {
        'object': doctor,
        'cancel_url': 'doctor_list',
    })


@login_required
def doctor_toggle(request, doctor_id):
    denied = require_role(request, 'ADMIN')
    if denied:
        return denied
    doctor = get_object_or_404(Doctor.objects.select_related('user'), id=doctor_id)
    if request.method == 'POST':
        doctor.user.is_active = not doctor.user.is_active
        doctor.user.save(update_fields=['is_active'])
        state = 'activated' if doctor.user.is_active else 'deactivated'
        messages.success(request, f'Doctor account {state}.')
    return redirect('doctor_list')


@login_required
def patient_list(request):
    denied = require_role(request, 'ADMIN')
    if denied:
        return denied
    patients = Patient.objects.select_related('user').all()
    return render(request, 'adminapp/patient_list.html', {'patients': patients})


@login_required
def patient_edit(request, patient_id):
    denied = require_role(request, 'ADMIN')
    if denied:
        return denied
    patient = get_object_or_404(Patient, id=patient_id)
    if request.method == 'POST':
        for field in ('name', 'dob', 'gender', 'bg', 'contact', 'address'):
            setattr(patient, field, request.POST.get(field))
        patient.save()
        patient.user.phone = patient.contact
        patient.user.save()
        messages.success(request, 'Patient updated successfully.')
        return redirect('patient_list')
    return render(request, 'adminapp/patient_edit.html', {'patient': patient})


@login_required
def patient_delete(request, patient_id):
    denied = require_role(request, 'ADMIN')
    if denied:
        return denied
    patient = get_object_or_404(Patient, id=patient_id)
    if request.method == 'POST':
        patient.user.delete()
        messages.success(request, 'Patient deleted successfully.')
        return redirect('patient_list')
    return render(request, 'adminapp/confirm_delete.html', {
        'object': patient,
        'cancel_url': 'patient_list',
    })


@login_required
def receptionist_list(request):
    denied = require_role(request, 'ADMIN')
    if denied:
        return denied
    receptionists = User.objects.filter(role='RECEPTIONIST').select_related(
        'receptionist_profile'
    ).order_by('username')
    return render(request, 'adminapp/receptionist_list.html', {
        'receptionists': receptionists,
    })


@login_required
def receptionist_add(request):
    denied = require_role(request, 'ADMIN')
    if denied:
        return denied
    if request.method == 'POST':
        username = request.POST.get('username', '').strip()
        email = request.POST.get('email', '').strip()
        password = request.POST.get('password')
        phone = request.POST.get('phone', '').strip()
        employee_id = request.POST.get('employee_id', '').strip()
        address = request.POST.get('address', '').strip()
        shift = request.POST.get('shift', '').upper()
        if (
            User.objects.filter(username__iexact=username).exists()
            or User.objects.filter(email__iexact=email).exists()
            or ReceptionistProfile.objects.filter(employee_id__iexact=employee_id).exists()
        ):
            messages.error(request, 'Username, email, or employee ID already exists.')
        elif not all((username, email, password, phone, employee_id, address)):
            messages.error(request, 'Complete all required receptionist details.')
        elif shift not in dict(ReceptionistProfile.SHIFT_CHOICES):
            messages.error(request, 'Select a valid work shift.')
        else:
            with transaction.atomic():
                user = User.objects.create_user(
                    username=username,
                    email=email,
                    password=password,
                    role='RECEPTIONIST',
                    phone=phone,
                )
                ReceptionistProfile.objects.create(
                    user=user,
                    employee_id=employee_id,
                    phone=phone,
                    address=address,
                    shift=shift,
                )
            messages.success(request, 'Receptionist added successfully.')
            return redirect('receptionist_list')
    return render(request, 'adminapp/receptionist_add.html')


@login_required
def receptionist_toggle(request, user_id):
    denied = require_role(request, 'ADMIN')
    if denied:
        return denied
    receptionist = get_object_or_404(User, id=user_id, role='RECEPTIONIST')
    if request.method == 'POST':
        receptionist.is_active = not receptionist.is_active
        receptionist.save(update_fields=['is_active'])
        messages.success(request, 'Receptionist status updated.')
    return redirect('receptionist_list')


@login_required
def appointment_list(request):
    denied = require_role(request, 'ADMIN')
    if denied:
        return denied
    appointments = Appointment.objects.select_related(
        'patient', 'doctor'
    ).order_by('-created_at')
    return render(request, 'adminapp/appointment_list.html', {
        'appointments': appointments,
    })
