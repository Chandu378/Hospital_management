from django.urls import path

from . import views

urlpatterns = [
    path('receptionist/dashboard/', views.dashboard, name='receptionist_dashboard'),
    path(
        'receptionist/patients/register/',
        views.register_patient,
        name='receptionist_register_patient',
    ),
    path(
        'receptionist/patients/search/',
        views.patient_search,
        name='receptionist_patient_search',
    ),
    path(
        'receptionist/appointments/book/',
        views.book_appointment,
        name='receptionist_book_appointment',
    ),
]
