# 🏥 Hospital Management System

A web-based **Hospital Management System** developed using Python and Django to simplify hospital operations through role-based access. The application provides separate dashboards and functionalities for Administrators, Doctors, Patients, and Receptionists.

The system helps manage patient records, doctor information, appointments, prescriptions, and hospital staff through a centralized platform.

## ✨ Features

### 1. User Authentication and Role-Based Access
- User registration and login.
- Secure password handling using Django authentication.
- Role-based dashboard redirection.
- Separate access permissions for Admin, Doctor, Patient, and Receptionist.
- Logout functionality.
- Staff account activation controlled by the administrator.

### 2. Admin Dashboard
- View hospital statistics.
- Manage doctor records.
- Add, edit, and delete doctors.
- Activate or deactivate doctor accounts.
- View and manage patient records.
- Manage receptionist accounts.
- Add receptionists and control their account status.
- View hospital appointments.

### 3. Doctor Dashboard
- View doctor dashboard and appointment statistics.
- View scheduled appointments.
- Filter appointments by date and status.
- Update appointment status.
- View patient information associated with appointments.
- Create prescriptions for appointments.

### 4. Patient Dashboard
- View personal profile information.
- View appointment history.
- Book appointments with available doctors.
- View appointment details and status.
- Access prescriptions.

### 5. Receptionist Dashboard
- View hospital appointment statistics.
- Register new patients.
- Search existing patients.
- Search patients using name, contact number, username, or email.
- Book appointments for patients.

### 6. Appointment Management
- Book appointments by selecting a doctor.
- Select appointment date and time.
- Provide the reason for consultation.
- Track appointment status:
  - Pending
  - Confirmed
  - Completed
  - Cancelled

### 7. Prescription Management
- Associate prescriptions with appointments.
- Store diagnosis details.
- Record prescribed medicines.
- Add instructions for patients.

## 🛠️ Technologies Used

| Technology | Purpose |
|---|---|
| Python | Backend programming |
| Django | Web framework |
| MySQL | Database management |
| HTML5 | Frontend structure |
| CSS3 | Styling and responsive design |
| Django ORM | Database operations |
| Django Authentication | User authentication and authorization |

## 📁 Project Structure

```text
Hospital_management/
│
├── accounts/
│   ├── views.py
│   └── urls.py
│
├── adminapp/
│   ├── views.py
│   ├── urls.py
│   └── ...
│
├── doctorapp/
│   ├── views.py
│   ├── urls.py
│   └── ...
│
├── patientapp/
│   ├── views.py
│   ├── urls.py
│   └── ...
│
├── receptionistapp/
│   ├── views.py
│   ├── urls.py
│   └── ...
│
├── hospitalapp/
│   ├── models.py
│   ├── access.py
│   └── ...
│
├── hospital_management/
│   ├── settings.py
│   ├── urls.py
│   ├── asgi.py
│   └── wsgi.py
│
├── static/
│   └── css/
│
├── manage.py
└── README.md
```

## ⚙️ Installation and Setup

### Prerequisites

Make sure you have installed:

- Python 3.x
- Django
- MySQL Server
- Git

### Step 1: Clone the Repository

```bash
git clone https://github.com/Chandu378/Hospital_management.git
```

Navigate to the project directory:

```bash
cd Hospital_management
```

### Step 2: Create a Virtual Environment

```bash
python3 -m venv venv
```

Activate the virtual environment.

**macOS / Linux:**

```bash
source venv/bin/activate
```

**Windows:**

```bash
venv\Scripts\activate
```

### Step 3: Install Dependencies

```bash
pip install -r requirements.txt
```

### Step 4: Configure MySQL Database

Create a MySQL database:

```sql
CREATE DATABASE hospital;
```

Configure your database connection in `hospital_management/settings.py`.

Make sure to configure the following:

- Database engine
- Database name
- Database username
- Database password
- Database host
- Database port

Use environment variables for database credentials and Django's secret key rather than committing sensitive values to GitHub.

### Step 5: Apply Migrations

```bash
python manage.py makemigrations
```

```bash
python manage.py migrate
```

### Step 6: Create a Superuser

```bash
python manage.py createsuperuser
```

Use the Django admin account to access administrative functionality and manage staff account activation.

### Step 7: Run the Development Server

```bash
python manage.py runserver
```

Open your browser and visit:

```text
http://127.0.0.1:8000/
```

## 🔐 User Roles and Permissions

| User Role | Access |
|---|---|
| Admin | Manages doctors, patients, receptionists, and appointments |
| Doctor | Manages appointments and prescriptions |
| Patient | Manages personal profile, appointments, and prescriptions |
| Receptionist | Registers patients, searches patient records, and books appointments |

**Account activation:** Patient accounts are activated upon registration. Doctor and receptionist registrations require administrator activation before login is permitted.

## 🗄️ Database Models

The project uses Django models to manage hospital data.

| Model | Description |
|---|---|
| User | Stores authentication details and user roles |
| Department | Stores hospital department information |
| Doctor | Stores doctor profiles and professional details |
| Patient | Stores patient personal and medical-related details |
| ReceptionistProfile | Stores receptionist employee information |
| Appointment | Stores patient-doctor appointment details |
| Prescription | Stores diagnosis, medicines, and instructions |

## 🔗 Repository

GitHub: https://github.com/Chandu378/Hospital_management

---

## 👩‍💻 Author

**Chandana Bollini**

GitHub: https://github.com/Chandu378
