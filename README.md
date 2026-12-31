# 🏢 Trinity Society Management System

A full-stack **Residential Society Management System** developed using Python Flask and PostgreSQL. The application simplifies day-to-day society operations by providing a centralized platform for managing residents, complaints, maintenance, staff, notices, and parking.

---

## 📌 Project Overview

Trinity Society Management System is designed to digitize residential society administration, reduce manual work, and make essential society services easier to manage through a web-based interface.

## 🛠️ Technology Stack

| Layer | Technology |
|---|---|
| Backend | Python, Flask |
| Database | PostgreSQL |
| Frontend | HTML5, CSS3, JavaScript |
| Database Connectivity | Psycopg2 |
| Development Environment | Visual Studio Code |

## ✨ Key Features

### 🔐 Authentication & Access Control
- User login and registration.
- Role-based access for residents and administrators.
- Session-based authentication.

### 📊 Dashboard
- Overview of society statistics.
- Resident and complaint summaries.
- Recent complaints and notices.
- Wing-wise society overview.

### 🏠 Resident & House Management
- View residents organized by residential wings.
- Access individual house details.
- View house occupants and parking information.

### 📝 Complaint Management
- Residents can submit complaints.
- Administrators can view and manage complaints.
- Track complaint status: Open, In Progress, and other available statuses.
- Assign staff members to complaints.

### 🔧 Maintenance Management
- Manage maintenance assignments.
- Associate complaints with staff members.
- Track maintenance status.

### 📢 Notice Management
- Publish society announcements.
- View notices posted by administrators.

### 👷 Staff Management
- View staff information.
- Add staff members through administrative access.

### 🚗 Parking Management
- View parking slot allocations.
- Manage parking information.

### 🌙 Dark & Light Mode
- Switch between dark and light themes.
- Theme preference persists using browser local storage.

---

## 🗄️ Database Structure

The application uses PostgreSQL for persistent data storage.

| Table | Purpose |
|---|---|
| House | Stores residential house and wing details |
| Resident | Stores resident information and account details |
| Parking | Maintains parking slot allocations |
| Complaint | Records resident complaints |
| Staff | Stores staff information |
| Maintenance | Tracks complaint assignments and maintenance status |
| Notice | Stores society announcements |

### Database Trigger

A PostgreSQL trigger automatically updates the associated complaint status to **In Progress** when a new maintenance assignment is inserted.

---

## 📁 Project Structure

```text
Trinity-Society-Management-System/
│
├── app.py
├── requirements.txt
├── README.md
│
├── static/
│   ├── css/
│   │   └── main.css
│   └── js/
│       └── main.js
│
└── templates/
    ├── base.html
    ├── dashboard.html
    ├── login.html
    ├── register.html
    ├── residents.html
    ├── house_detail.html
    ├── complaints_admin.html
    ├── complaints_resident.html
    ├── raise_complaint.html
    ├── maintenance.html
    ├── notices.html
    ├── staff.html
    └── parking.html
```

---

## ⚙️ Installation & Setup

### Prerequisites

Make sure the following are installed:

- Python 3.10 or later
- PostgreSQL
- Git

### 1. Clone the Repository

```bash
git clone YOUR_REPOSITORY_URL
```

Navigate into the project directory:

```bash
cd Trinity-Society-Management-System
```

### 2. Create a Virtual Environment

```bash
python -m venv venv
```

Activate it on Windows:

```powershell
.\venv\Scripts\Activate.ps1
```

### 3. Install Dependencies

```bash
python -m pip install -r requirements.txt
```

### 4. Configure PostgreSQL

Create a PostgreSQL database:

```sql
CREATE DATABASE trinity_db;
```

Configure the database connection and Flask secret key using environment variables.

| Environment Variable | Description |
|---|---|
| `DB_PASSWORD` | PostgreSQL password |
| `FLASK_SECRET_KEY` | Flask session security key |

**Security:** Never commit database passwords, secret keys, or `.env` files to GitHub.

### 5. Initialize the Database

Ensure the PostgreSQL tables, relationships, and trigger are created using the database schema compatible with this project.

### 6. Run the Application

```bash
python app.py
```

Open the application in your browser:

```text
http://127.0.0.1:5000
```

---

## 🔒 Security Notes

- Keep database credentials outside the source code.
- Use a secure Flask secret key.
- Do not publish real user credentials.
- Keep environment files excluded through `.gitignore`.

---

## 🚀 Future Enhancements

- Password hashing and stronger authentication.
- Email notifications for complaints and notices.
- Online maintenance payment integration.
- Advanced reporting and analytics.
- Improved mobile responsiveness.

---

## 📄 License

This project is available for educational and learning purposes. Licensing terms can be added separately if the project is distributed publicly.

---

<p align="center">

**Trinity Society Management System**

*Simplifying Residential Society Management Through Technology.*

</p>