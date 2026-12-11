# EMS Pro — Employee Management System

A full-stack, production-ready Employee Management System built with **Django**, **Bootstrap 5**, **Chart.js**, and **SQLite**.

![Python](https://img.shields.io/badge/Python-3.10+-blue?style=flat-square&logo=python)
![Django](https://img.shields.io/badge/Django-4.2-green?style=flat-square&logo=django)
![Bootstrap](https://img.shields.io/badge/Bootstrap-5.3-purple?style=flat-square&logo=bootstrap)
![License](https://img.shields.io/badge/License-MIT-yellow?style=flat-square)

---

## ✨ Features

- **Authentication** — Login, Register, Forgot/Change Password, Role-Based Access (Admin & Employee)
- **Dashboard** — Stat cards, Chart.js analytics, activity feed, quick actions
- **Employee CRUD** — Add, edit, delete, view, search, filter, sort, paginate
- **Departments** — Full CRUD with head assignment and employee count
- **Attendance** — Daily bulk marking, calendar view, monthly reports
- **Leave Management** — Apply, approve/reject, history with status tracking
- **Salary Module** — Monthly records with bonus/deductions, payment tracking
- **Reports** — Employee, attendance, leave, department reports with CSV/Excel/PDF export
- **Dark Mode** — Toggle with localStorage persistence
- **Audit Trail** — Activity logging for all operations
- **Responsive Design** — Mobile-first with Bootstrap 5
- **Security** — CSRF, login required, role-based access, password hashing

---

## 🛠️ Tech Stack

| Layer | Technology |
|-------|------------|
| Backend | Python 3.10+, Django 4.2 |
| Frontend | HTML5, CSS3, JavaScript (ES6+) |
| UI Framework | Bootstrap 5, Font Awesome 6 |
| Charts | Chart.js 4 |
| Database | SQLite (default), MySQL (configurable) |
| Export | openpyxl (Excel), xhtml2pdf (PDF) |
| Deployment | Gunicorn + WhiteNoise |

---

## 🚀 Quick Start

### 1. Clone the repository

```bash
git clone <repo-url>
cd EMS
```

### 2. Create virtual environment

```bash
python -m venv venv
# Windows
venv\Scripts\activate
# macOS/Linux
source venv/bin/activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Run migrations

```bash
python manage.py makemigrations
python manage.py migrate
```

### 5. Create superuser (Admin account)

```bash
python manage.py createsuperuser
```

When prompted, set the role to ADMIN in Django Admin after creation, or use the shell:

```bash
python manage.py shell
>>> from accounts.models import CustomUser
>>> user = CustomUser.objects.get(username='admin')
>>> user.role = 'ADMIN'
>>> user.save()
```

### 6. Run the server

```bash
python manage.py runserver
```

Visit **http://127.0.0.1:8000** in your browser.

---

## 🗄️ Switching to MySQL

1. Install MySQL client: `pip install mysqlclient`
2. Open `ems_project/settings.py`
3. Comment out the SQLite `DATABASES` block
4. Uncomment the MySQL `DATABASES` block
5. Update credentials (DB name, user, password, host, port)
6. Run `python manage.py migrate`

---

## 📁 Project Structure

```
EMS/
├── ems_project/          # Django project configuration
├── accounts/             # Authentication & user management
├── dashboard/            # Dashboard analytics
├── employees/            # Employee CRUD
├── departments/          # Department management
├── attendance/           # Attendance tracking
├── leaves/               # Leave management
├── salary/               # Salary & payroll
├── reports/              # Report generation & export
├── core/                 # Shared utilities, middleware, mixins
├── templates/            # Global templates & components
├── static/               # CSS, JS, images
├── media/                # Uploaded files
├── fixtures/             # Sample data
├── requirements.txt
├── manage.py
└── README.md
```

---

## 🔐 Default Roles

| Role | Capabilities |
|------|-------------|
| **Admin** | Full access — manage employees, departments, attendance, leave, salary, reports |
| **Employee** | View dashboard, apply leave, view own records |

---

## 📊 Reports & Export

- **CSV** — Available for all report types
- **Excel** — Employee reports (requires openpyxl)
- **PDF** — Employee reports (requires xhtml2pdf)

---

## 🌐 Deployment

### Render / Railway / PythonAnywhere

1. Set `DEBUG = False` in settings
2. Set `SECRET_KEY` from environment variable
3. Configure `ALLOWED_HOSTS`
4. Set up static file serving with WhiteNoise (already configured)
5. Run `python manage.py collectstatic`

---

## 📜 License

This project is open-source under the MIT License.

---

Built with ❤️ using Django, Bootstrap 5, and Chart.js.
