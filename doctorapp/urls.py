from django.urls import path

from . import views

urlpatterns = [
    path('doctors/', views.dashboard, name='doctor_dashboard'),
    path('doctor/appointments/', views.appointments, name='doctor_appointments'),
    path(
        'doctor/appointments/<int:appointment_id>/status/',
        views.update_appointment_status,
        name='update_appointment_status',
    ),
    path(
        'doctor/appointments/<int:appointment_id>/prescription/',
        views.add_prescription,
        name='add_prescription',
    ),
]
