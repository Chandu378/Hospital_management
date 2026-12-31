
from django.db import models
from django.conf import settings
from django.contrib.auth.models import AbstractUser


class Department(models.Model):
    name = models.CharField(max_length=200)
    location = models.CharField(max_length=200)
    description = models.TextField()

    def __str__(self):
        return self.name


class Doctor(models.Model):
    GENDER_CHOICES = [
        ('MALE', 'Male'),
        ('FEMALE', 'Female'),
        ('OTHER', 'Other'),
    ]
    name = models.CharField(max_length=200)
    email = models.EmailField(max_length=254, unique=True)
    salary = models.DecimalField(max_digits=10, decimal_places=2)
    specialization = models.CharField(max_length=300)
    qualification = models.CharField(max_length=200)
    experience = models.IntegerField()
    phone = models.CharField(max_length=15)
    medical_registration_number = models.CharField(
        max_length=100,
        unique=True,
        null=True,
        blank=True,
    )
    gender = models.CharField(max_length=10, choices=GENDER_CHOICES)
    joining_date = models.DateField()

    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='doctor'
    )

    department = models.ForeignKey(
        Department,
        on_delete=models.CASCADE,
        related_name='doctors'
    )

    def __str__(self):
        return self.name


class Patient(models.Model):

    GENDER_CHOICES = [
        ('MALE', 'Male'),
        ('FEMALE', 'Female'),
        ('OTHER', 'Other'),
    ]

    name = models.CharField(max_length=200)
    dob = models.DateField()
    gender = models.CharField(max_length=10, choices=GENDER_CHOICES)
    bg = models.CharField(max_length=15)
    contact = models.CharField(max_length=15)
    address = models.TextField()

    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='patient'
    )

    def __str__(self):
        return self.name


class ReceptionistProfile(models.Model):
    SHIFT_CHOICES = [
        ('DAY', 'Day'),
        ('EVENING', 'Evening'),
        ('NIGHT', 'Night'),
    ]

    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='receptionist_profile',
    )
    employee_id = models.CharField(max_length=50, unique=True)
    phone = models.CharField(max_length=15)
    address = models.TextField(blank=True)
    shift = models.CharField(max_length=10, choices=SHIFT_CHOICES, default='DAY')

    def __str__(self):
        return f"{self.user.get_full_name() or self.user.username} ({self.employee_id})"


class Appointment(models.Model):

    STATUS_CHOICES = [
        ('PENDING', 'Pending'),
        ('CONFIRMED', 'Confirmed'),
        ('COMPLETED', 'Completed'),
        ('CANCELLED', 'Cancelled'),
    ]

    appoint_date = models.DateField()
    appoint_time = models.TimeField()

    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default='PENDING'
    )

    reason = models.TextField()

    created_at = models.DateTimeField(auto_now_add=True)

    patient = models.ForeignKey(
        Patient,
        on_delete=models.CASCADE,
        related_name='appointments'
    )

    doctor = models.ForeignKey(
        Doctor,
        on_delete=models.CASCADE,
        related_name='appointments'
    )

    def __str__(self):
        return f"{self.patient.name} - {self.doctor.name} - {self.appoint_date}"


class Prescription(models.Model):
    appointment = models.OneToOneField(
        Appointment,
        on_delete=models.CASCADE,
        related_name='prescription'
    )
    diagnosis = models.TextField()
    medicines = models.TextField()
    instructions = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Prescription for {self.appointment.patient.name}"


class User(AbstractUser):

    ROLE_CHOICES = [
        ('ADMIN', 'Admin'),
        ('DOCTOR', 'Doctor'),
        ('PATIENT', 'Patient'),
        ('RECEPTIONIST', 'Receptionist'),
    ]

    role = models.CharField(
        max_length=20,
        choices=ROLE_CHOICES
    )

    phone = models.CharField(max_length=15, blank=True)

    REQUIRED_FIELDS = ['email', 'role']
