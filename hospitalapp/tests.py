from datetime import timedelta

from django.contrib.auth import authenticate
from django.test import Client, TestCase
from django.urls import reverse
from django.utils import timezone

from .models import Appointment, Department, Doctor, Patient, User


class LoginRouteTests(TestCase):
    def test_root_displays_login_and_registration_has_its_own_route(self):
        self.assertEqual(self.client.get('/').status_code, 200)
        self.assertEqual(self.client.get('/register/').status_code, 200)

    def test_registration_page_offers_only_supported_public_roles(self):
        response = self.client.get(reverse('register'))

        self.assertContains(response, 'name="confirm_password"')
        self.assertContains(response, 'value="PATIENT"')
        self.assertContains(response, 'value="DOCTOR"')
        self.assertContains(response, 'value="RECEPTIONIST"')
        self.assertNotContains(response, 'value="ADMIN"')

    def test_patient_registration_creates_active_patient_account(self):
        response = self.client.post(
            reverse('register'),
            {
                'name': 'Registered Patient',
                'username': 'registered-patient',
                'email': 'registered-patient@example.com',
                'password': 'secure-pass-123',
                'confirm_password': 'secure-pass-123',
                'role': 'PATIENT',
                'dob': (timezone.localdate() - timedelta(days=9000)).isoformat(),
                'patient_gender': 'OTHER',
                'blood_group': 'O+',
                'contact': '1234567890',
                'address': 'Patient address',
            },
        )

        self.assertRedirects(response, reverse('login'))
        registered_user = User.objects.get(username='registered-patient')
        self.assertTrue(registered_user.is_active)
        self.assertEqual(registered_user.role, 'PATIENT')
        self.assertEqual(registered_user.patient.name, 'Registered Patient')

    def test_doctor_registration_creates_inactive_doctor_account(self):
        department = Department.objects.create(
            name='Neurology',
            location='North Wing',
            description='Neurology department',
        )

        response = self.client.post(
            reverse('register'),
            {
                'name': 'Registered Doctor',
                'username': 'registered-doctor',
                'email': 'registered-doctor@example.com',
                'password': 'secure-pass-123',
                'confirm_password': 'secure-pass-123',
                'role': 'DOCTOR',
                'doctor_phone': '1234567890',
                'medical_registration_number': 'MED-REG-1001',
                'specialization': 'Neurology',
                'qualification': 'MBBS',
                'experience': '4',
                'doctor_gender': 'OTHER',
                'joining_date': timezone.localdate().isoformat(),
                'department': str(department.id),
            },
        )

        self.assertRedirects(response, reverse('login'))
        registered_user = User.objects.get(username='registered-doctor')
        self.assertFalse(registered_user.is_active)
        self.assertEqual(registered_user.role, 'DOCTOR')
        self.assertEqual(registered_user.doctor.department, department)
        self.assertEqual(registered_user.doctor.medical_registration_number, 'MED-REG-1001')
        self.assertIsNone(authenticate(
            username='registered-doctor',
            password='secure-pass-123',
        ))

    def test_receptionist_registration_requires_admin_activation(self):
        response = self.client.post(
            reverse('register'),
            {
                'name': 'Registered Receptionist',
                'username': 'registered-receptionist',
                'email': 'registered-receptionist@example.com',
                'password': 'secure-pass-123',
                'confirm_password': 'secure-pass-123',
                'role': 'RECEPTIONIST',
                'receptionist_phone': '1234567890',
                'receptionist_address': 'Reception address',
                'shift': 'EVENING',
            },
        )

        self.assertRedirects(response, reverse('login'))
        registered_user = User.objects.get(username='registered-receptionist')
        self.assertFalse(registered_user.is_active)
        self.assertEqual(registered_user.role, 'RECEPTIONIST')
        self.assertTrue(registered_user.receptionist_profile.employee_id.startswith('REC-'))
        self.assertEqual(registered_user.receptionist_profile.address, 'Reception address')
        self.assertEqual(registered_user.receptionist_profile.shift, 'EVENING')

        admin_user = User.objects.create_user(
            username='registration-admin',
            email='registration-admin@example.com',
            password='test-password-123',
            role='ADMIN',
        )
        self.client.force_login(admin_user)
        activation_response = self.client.post(
            reverse('receptionist_toggle', args=[registered_user.id])
        )
        self.assertRedirects(activation_response, reverse('receptionist_list'))
        registered_user.refresh_from_db()
        self.assertTrue(registered_user.is_active)

    def test_receptionist_registration_does_not_ask_for_employee_id(self):
        response = self.client.get(reverse('register'))

        self.assertNotContains(response, 'name="employee_id"')
        self.assertNotContains(response, 'Employee ID')

    def test_invalid_registration_role_does_not_create_account(self):
        response = self.client.post(
            reverse('register'),
            {
                'name': 'Invalid Role',
                'username': 'invalid-role',
                'email': 'invalid-role@example.com',
                'password': 'secure-pass-123',
                'confirm_password': 'secure-pass-123',
                'role': 'ADMIN',
            },
        )

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Select whether you are registering')
        self.assertFalse(User.objects.filter(username='invalid-role').exists())


class PatientPortalTests(TestCase):
    def setUp(self):
        self.department = Department.objects.create(
            name='Cardiology',
            location='Main Building',
            description='Heart care',
        )
        self.patient_user = User.objects.create_user(
            username='patient',
            email='patient@example.com',
            password='test-password-123',
            role='PATIENT',
        )
        self.patient = Patient.objects.create(
            name='Test Patient',
            dob=timezone.localdate() - timedelta(days=9000),
            gender='OTHER',
            bg='O+',
            contact='1234567890',
            address='Test address',
            user=self.patient_user,
        )
        doctor_user = User.objects.create_user(
            username='portal-doctor',
            email='portal-doctor@example.com',
            password='test-password-123',
            role='DOCTOR',
        )
        self.doctor = Doctor.objects.create(
            name='Portal Doctor',
            email='portal-doctor@example.com',
            salary='50000.00',
            specialization='Cardiology',
            qualification='MBBS',
            experience=5,
            phone='1234567890',
            gender='OTHER',
            joining_date=timezone.localdate(),
            user=doctor_user,
            department=self.department,
        )
        self.client.force_login(self.patient_user)

    def test_unauthenticated_patients_are_redirected_to_login(self):
        self.client.logout()

        response = self.client.get(reverse('patient_dashboard'))

        self.assertRedirects(
            response,
            f"{reverse('login')}?next={reverse('patient_dashboard')}",
        )

    def test_patient_dashboard_links_and_patient_pages_work(self):
        dashboard = self.client.get(reverse('patient_dashboard'))

        self.assertEqual(dashboard.status_code, 200)
        self.assertContains(dashboard, reverse('patient_profile'))
        self.assertContains(dashboard, reverse('patient_book_appointment'))
        for page_name in (
            'patient_profile',
            'patient_appointments',
            'patient_prescriptions',
            'patient_book_appointment',
        ):
            with self.subTest(page=page_name):
                self.assertEqual(self.client.get(reverse(page_name)).status_code, 200)

    def test_patient_can_book_a_future_appointment(self):
        appointment_date = timezone.localdate() + timedelta(days=1)

        response = self.client.post(
            reverse('patient_book_appointment'),
            {
                'doctor': self.doctor.id,
                'appoint_date': appointment_date.isoformat(),
                'appoint_time': '10:30',
                'reason': 'Follow-up consultation',
            },
        )

        self.assertRedirects(response, reverse('patient_appointments'))
        appointment = Appointment.objects.get(patient=self.patient)
        self.assertEqual(appointment.doctor, self.doctor)
        self.assertEqual(appointment.status, 'PENDING')
        self.assertEqual(appointment.reason, 'Follow-up consultation')

    def test_patient_cannot_book_an_appointment_in_the_past(self):
        response = self.client.post(
            reverse('patient_book_appointment'),
            {
                'doctor': self.doctor.id,
                'appoint_date': (timezone.localdate() - timedelta(days=1)).isoformat(),
                'appoint_time': '10:30',
                'reason': 'Follow-up consultation',
            },
        )

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Choose a future date and time')
        self.assertFalse(Appointment.objects.exists())


class DoctorDashboardTests(TestCase):
    def setUp(self):
        self.department = Department.objects.create(
            name='Cardiology',
            location='Main Building',
            description='Heart care',
        )
        self.doctor_user = User.objects.create_user(
            username='doctor',
            email='doctor@example.com',
            password='test-password-123',
            role='DOCTOR',
        )
        self.doctor = Doctor.objects.create(
            name='Dr. Test',
            email='doctor@example.com',
            salary='50000.00',
            specialization='Cardiology',
            qualification='MBBS',
            experience=5,
            phone='1234567890',
            gender='OTHER',
            joining_date=timezone.localdate(),
            user=self.doctor_user,
            department=self.department,
        )
        self.today = timezone.localdate()
        self.patient = self.create_patient('patient-one')
        self.other_patient = self.create_patient('patient-two')

    def create_patient(self, username):
        user = User.objects.create_user(
            username=username,
            email=f'{username}@example.com',
            password='test-password-123',
            role='PATIENT',
        )
        return Patient.objects.create(
            name=username,
            dob=self.today,
            gender='OTHER',
            bg='O+',
            contact='1234567890',
            address='Test address',
            user=user,
        )

    def create_appointment(self, patient, appoint_date, status, hour=10):
        return Appointment.objects.create(
            patient=patient,
            doctor=self.doctor,
            appoint_date=appoint_date,
            appoint_time=f'{hour:02d}:00',
            reason='Consultation',
            status=status,
        )

    def test_dashboard_shows_schedule_counts_and_next_appointment(self):
        self.create_appointment(
            self.patient,
            self.today - timedelta(days=1),
            'PENDING',
            hour=9,
        )
        self.create_appointment(self.other_patient, self.today, 'COMPLETED', hour=11)
        self.create_appointment(self.patient, self.today, 'CANCELLED', hour=13)
        next_appointment = self.create_appointment(
            self.patient,
            self.today + timedelta(days=1),
            'CONFIRMED',
            hour=12,
        )

        self.client.force_login(self.doctor_user)
        response = self.client.get(reverse('doctor_dashboard'))

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.context['today_count'], 2)
        self.assertEqual(response.context['pending_count'], 1)
        self.assertEqual(response.context['completed_this_month'], 1)
        self.assertEqual(response.context['patient_count'], 2)
        self.assertEqual(response.context['next_appointment'], next_appointment)
        self.assertEqual(len(response.context['today_appointments']), 2)

    def test_appointments_can_be_filtered_by_date_and_status(self):
        pending = self.create_appointment(self.patient, self.today, 'PENDING')
        self.create_appointment(self.other_patient, self.today, 'COMPLETED')

        self.client.force_login(self.doctor_user)
        response = self.client.get(
            reverse('doctor_appointments'),
            {'date': self.today.isoformat(), 'status': 'PENDING'},
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(list(response.context['appointments']), [pending])

    def test_status_update_works_with_a_fresh_csrf_token(self):
        appointment = self.create_appointment(self.patient, self.today, 'PENDING')
        client = Client(enforce_csrf_checks=True)
        client.force_login(self.doctor_user)

        appointments_page = client.get(reverse('doctor_appointments'))
        csrf_token = client.cookies['csrftoken'].value
        response = client.post(
            reverse('update_appointment_status', args=[appointment.id]),
            {'csrfmiddlewaretoken': csrf_token, 'status': 'CONFIRMED'},
        )

        self.assertEqual(appointments_page.status_code, 200)
        self.assertRedirects(response, reverse('doctor_appointments'))
        appointment.refresh_from_db()
        self.assertEqual(appointment.status, 'CONFIRMED')

    def test_prescription_editor_uses_doctor_portal_layout(self):
        appointment = self.create_appointment(self.patient, self.today, 'CONFIRMED')
        self.client.force_login(self.doctor_user)

        response = self.client.get(
            reverse('add_prescription', args=[appointment.id])
        )

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'patient-summary')
        self.assertContains(response, 'Save Prescription')
        self.assertContains(response, 'css/admin_forms.css')

    def test_admin_can_activate_a_pending_doctor_account(self):
        self.doctor_user.is_active = False
        self.doctor_user.save(update_fields=['is_active'])
        admin_user = User.objects.create_user(
            username='admin',
            email='admin@example.com',
            password='test-password-123',
            role='ADMIN',
        )
        self.client.force_login(admin_user)

        response = self.client.post(
            reverse('doctor_toggle', args=[self.doctor.id])
        )

        self.assertRedirects(response, reverse('doctor_list'))
        self.doctor_user.refresh_from_db()
        self.assertTrue(self.doctor_user.is_active)
