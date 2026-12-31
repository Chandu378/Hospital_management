from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db.models import Q
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from django.utils.dateparse import parse_date

from hospitalapp.access import require_role
from hospitalapp.models import Appointment, Doctor, Prescription


@login_required
def dashboard(request):
    denied = require_role(request, 'DOCTOR')
    if denied:
        return denied
    doctor = get_object_or_404(Doctor, user=request.user)
    today = timezone.localdate()
    now = timezone.localtime().time()
    doctor_appointments = Appointment.objects.filter(doctor=doctor)
    today_appointments = doctor_appointments.filter(
        appoint_date=today
    ).select_related('patient').order_by('appoint_time')
    next_appointment = doctor_appointments.filter(
        Q(appoint_date__gt=today)
        | Q(appoint_date=today, appoint_time__gte=now),
        status__in=['PENDING', 'CONFIRMED'],
    ).select_related('patient').order_by('appoint_date', 'appoint_time').first()
    return render(request, 'doctorapp/doctor_dashboard.html', {
        'doctor': doctor,
        'today': today,
        'today_appointments': today_appointments,
        'next_appointment': next_appointment,
        'today_count': today_appointments.count(),
        'pending_count': doctor_appointments.filter(status='PENDING').count(),
        'completed_this_month': doctor_appointments.filter(
            status='COMPLETED',
            appoint_date__year=today.year,
            appoint_date__month=today.month,
        ).count(),
        'patient_count': doctor_appointments.values('patient_id').distinct().count(),
    })


@login_required
def appointments(request):
    denied = require_role(request, 'DOCTOR')
    if denied:
        return denied
    doctor = get_object_or_404(Doctor, user=request.user)
    selected_date = request.GET.get('date', '').strip()
    selected_status = request.GET.get('status', '').strip()
    appointment_rows = Appointment.objects.filter(
        doctor=doctor
    ).select_related('patient')

    if selected_date:
        appointment_date = parse_date(selected_date)
        if appointment_date is None:
            messages.error(request, 'Please provide a valid appointment date.')
        else:
            appointment_rows = appointment_rows.filter(appoint_date=appointment_date)

    if selected_status:
        if selected_status not in dict(Appointment.STATUS_CHOICES):
            messages.error(request, 'Please select a valid appointment status.')
        else:
            appointment_rows = appointment_rows.filter(status=selected_status)

    appointment_rows = appointment_rows.order_by('-appoint_date', '-appoint_time')
    return render(request, 'doctorapp/doctor_appointments.html', {
        'appointments': appointment_rows,
        'selected_date': selected_date,
        'selected_status': selected_status,
        'status_choices': Appointment.STATUS_CHOICES,
    })


@login_required
def update_appointment_status(request, appointment_id):
    denied = require_role(request, 'DOCTOR')
    if denied:
        return denied
    doctor = get_object_or_404(Doctor, user=request.user)
    appointment = get_object_or_404(
        Appointment,
        id=appointment_id,
        doctor=doctor,
    )
    if request.method == 'POST':
        status = request.POST.get('status')
        if status in dict(Appointment.STATUS_CHOICES):
            appointment.status = status
            appointment.save(update_fields=['status'])
            messages.success(request, 'Appointment status updated.')
    return redirect('doctor_appointments')


@login_required
def add_prescription(request, appointment_id):
    denied = require_role(request, 'DOCTOR')
    if denied:
        return denied
    doctor = get_object_or_404(Doctor, user=request.user)
    appointment = get_object_or_404(
        Appointment,
        id=appointment_id,
        doctor=doctor,
    )
    prescription = getattr(appointment, 'prescription', None)
    if request.method == 'POST':
        Prescription.objects.update_or_create(
            appointment=appointment,
            defaults={
                'diagnosis': request.POST.get('diagnosis'),
                'medicines': request.POST.get('medicines'),
                'instructions': request.POST.get('instructions', ''),
            },
        )
        messages.success(request, 'Prescription saved successfully.')
        return redirect('doctor_appointments')
    return render(request, 'doctorapp/prescription_form.html', {
        'appointment': appointment,
        'prescription': prescription,
    })
