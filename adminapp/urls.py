from django.urls import path

from . import views

urlpatterns = [
    path('admin-dashboard/', views.dashboard, name='admin_dashboard'),
    path('doctor/list/', views.doctor_list, name='doctor_list'),
    path('doctors/add/', views.doctor_add, name='doctor_add'),
    path('doctors/edit/<int:doctor_id>/', views.doctor_edit, name='doctor_edit'),
    path('doctors/delete/<int:doctor_id>/', views.doctor_delete, name='doctor_delete'),
    path('doctors/<int:doctor_id>/toggle/', views.doctor_toggle, name='doctor_toggle'),
    path('patient/list/', views.patient_list, name='patient_list'),
    path('patient/edit/<int:patient_id>/', views.patient_edit, name='patient_edit'),
    path('patient/delete/<int:patient_id>/', views.patient_delete, name='patient_delete'),
    path('receptionists/', views.receptionist_list, name='receptionist_list'),
    path('receptionists/add/', views.receptionist_add, name='receptionist_add'),
    path('receptionists/<int:user_id>/toggle/', views.receptionist_toggle, name='receptionist_toggle'),
    path('appointments/', views.appointment_list, name='appointment_list'),
]
