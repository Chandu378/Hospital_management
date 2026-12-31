from django.urls import path

from . import views

urlpatterns = [
    path('patient-dashboard/', views.dashboard, name='patient_dashboard'),
    path('patient/profile/', views.profile, name='patient_profile'),
    path('patient/appointments/', views.appointments, name='patient_appointments'),
    path('patient/book/', views.book_appointment, name='patient_book_appointment'),
    path('patient/prescriptions/', views.prescriptions, name='patient_prescriptions'),
]
