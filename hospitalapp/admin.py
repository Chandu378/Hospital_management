from django.contrib import admin
from .models import Department, Doctor, Patient, ReceptionistProfile, Appointment, Prescription, User

admin.site.register([Department, Doctor, Patient, ReceptionistProfile, Appointment, Prescription, User])
