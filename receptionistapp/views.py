from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db import transaction
from django.db.models import Q
from django.shortcuts import redirect, render
from django.utils import timezone

from hospitalapp.access import require_role
from hospitalapp.models import Appointment, Doctor, Patient, User


@login_required
def dashboard(request):
    denied = require_role(request, 'RECEPTIONIST')
    if denied:
        return denied
    today = timezone.localdate()
    return render(request, 'receptionistapp/receptionist_dashboard.html', {
        'today': today,
        'today_appointments': Appointment.objects.filter(
            appoint_date=today
        ).select_related('patient', 'doctor').order_by('appoint_time'),
        'patient_count': Patient.objects.count(),
        'doctor_count': Doctor.objects.count(),
    })


@login_required
def register_patient(request):
    denied = require_role(request, 'RECEPTIONIST')
    if denied:
        return denied
    if request.method == 'POST':
        name = request.POST.get('name')
        username = request.POST.get('username')
        email = request.POST.get('email')
        password = request.POST.get('password')
        dob = request.POST.get('dob')
        gender = request.POST.get('gender')
        blood_group = request.POST.get('blood_group')
        contact = request.POST.get('contact')
        address = request.POST.get('address')
        if (
            User.objects.filter(username=username).exists()
            or User.objects.filter(email__iexact=email).exists()
        ):
            messages.error(request, 'Username or email already exists.')
        else:
            with transaction.atomic():
                user = User.objects.create_user(
                    username=username,
                    email=email,
                    password=password,
                    role='PATIENT',
                    phone=contact,
                )
                Patient.objects.create(
                    name=name,
                    dob=dob,
                    gender=gender,
                    bg=blood_group,
                    contact=contact,
                    address=address,
                    user=user,
                )
            messages.success(request, 'Patient registered successfully.')
            return redirect('receptionist_patient_search')
    return render(request, 'receptionistapp/receptionist_register_patient.html')


@login_required
def patient_search(request):
    denied = require_role(request, 'RECEPTIONIST')
    if denied:
        return denied
    query = request.GET.get('q', '').strip()
    patients = Patient.objects.select_related('user').all()
    if query:
        patients = patients.filter(
            Q(name__icontains=query)
            | Q(contact__icontains=query)
            | Q(user__username__icontains=query)
            | Q(user__email__icontains=query)
        )
    return render(request, 'receptionistapp/receptionist_patient_search.html', {
        'patients': patients,
        'query': query,
    })


@login_required
def book_appointment(request):
    denied = require_role(request, 'RECEPTIONIST')
    if denied:
        return denied
    if request.method == 'POST':
        Appointment.objects.create(
            patient_id=request.POST.get('patient'),
            doctor_id=request.POST.get('doctor'),
            appoint_date=request.POST.get('appoint_date'),
            appoint_time=request.POST.get('appoint_time'),
            reason=request.POST.get('reason'),
            status='CONFIRMED',
        )
        messages.success(request, 'Appointment booked successfully.')
        return redirect('receptionist_dashboard')
    return render(request, 'receptionistapp/appointment_book.html', {
        'patients': Patient.objects.all(),
        'doctors': Doctor.objects.select_related('department').all(),
    })
