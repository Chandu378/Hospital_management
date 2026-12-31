from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db.models import Q
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from django.utils.dateparse import parse_date, parse_time

from hospitalapp.access import require_role
from hospitalapp.models import Appointment, Doctor, Patient, Prescription


@login_required
def dashboard(request):
    denied = require_role(request, 'PATIENT')
    if denied:
        return denied
    patient = get_object_or_404(Patient, user=request.user)
    today = timezone.localdate()
    now = timezone.localtime().time()
    patient_appointments = Appointment.objects.filter(patient=patient)
    appointments = patient_appointments.select_related('doctor').order_by(
        '-appoint_date', '-appoint_time'
    )[:5]
    next_appointment = patient_appointments.filter(
        Q(appoint_date__gt=today)
        | Q(appoint_date=today, appoint_time__gte=now),
        status__in=['PENDING', 'CONFIRMED'],
    ).select_related('doctor').order_by('appoint_date', 'appoint_time').first()
    return render(request, 'patientapp/patient_dashboard.html', {
        'patient': patient,
        'appointments': appointments,
        'next_appointment': next_appointment,
        'appointment_count': patient_appointments.count(),
        'prescription_count': Prescription.objects.filter(
            appointment__patient=patient
        ).count(),
    })


@login_required
def profile(request):
    denied = require_role(request, 'PATIENT')
    if denied:
        return denied
    patient = get_object_or_404(Patient, user=request.user)
    return render(request, 'patientapp/patient_profile.html', {'patient': patient})


@login_required
def appointments(request):
    denied = require_role(request, 'PATIENT')
    if denied:
        return denied
    patient = get_object_or_404(Patient, user=request.user)
    appointment_rows = Appointment.objects.filter(
        patient=patient
    ).select_related('doctor').order_by('-appoint_date', '-appoint_time')
    return render(request, 'patientapp/patient_appointments.html', {
        'appointments': appointment_rows,
    })


@login_required
def book_appointment(request):
    denied = require_role(request, 'PATIENT')
    if denied:
        return denied
    patient = get_object_or_404(Patient, user=request.user)
    if request.method == 'POST':
        doctor_id = request.POST.get('doctor', '').strip()
        date_value = request.POST.get('appoint_date', '').strip()
        time_value = request.POST.get('appoint_time', '').strip()
        reason = request.POST.get('reason', '').strip()
        appointment_date = parse_date(date_value)
        appointment_time = parse_time(time_value)

        try:
            doctor_id = int(doctor_id)
        except (TypeError, ValueError):
            doctor_id = None
        doctor = Doctor.objects.filter(pk=doctor_id).first() if doctor_id else None

        errors = []
        if doctor is None:
            errors.append('Please select a valid doctor.')
        if appointment_date is None:
            errors.append('Please select a valid appointment date.')
        if appointment_time is None:
            errors.append('Please select a valid appointment time.')
        if not reason:
            errors.append('Please enter a reason for the appointment.')

        if appointment_date and appointment_time:
            today = timezone.localdate()
            current_time = timezone.localtime().time()
            if appointment_date < today or (
                appointment_date == today and appointment_time <= current_time
            ):
                errors.append('Choose a future date and time for the appointment.')

        if errors:
            for error in errors:
                messages.error(request, error)
        else:
            Appointment.objects.create(
                patient=patient,
                doctor=doctor,
                appoint_date=appointment_date,
                appoint_time=appointment_time,
                reason=reason,
                status='PENDING',
            )
            messages.success(request, 'Appointment request submitted successfully.')
            return redirect('patient_appointments')

    return render(request, 'patientapp/patient_book_appointment.html', {
        'doctors': Doctor.objects.select_related('department').all(),
        'today': timezone.localdate(),
        'form_data': request.POST if request.method == 'POST' else {},
    })


@login_required
def prescriptions(request):
    denied = require_role(request, 'PATIENT')
    if denied:
        return denied
    patient = get_object_or_404(Patient, user=request.user)
    patient_prescriptions = Prescription.objects.filter(
        appointment__patient=patient
    ).select_related('appointment', 'appointment__doctor').order_by('-created_at')
    return render(request, 'patientapp/patient_prescriptions.html', {
        'prescriptions': patient_prescriptions,
    })
