# Trinity Society Management System

A full-stack web application for managing a residential society built with Flask + PostgreSQL.

---

## 📦 Tech Stack
- **Backend**: Python Flask
- **Database**: PostgreSQL
- **Frontend**: HTML, CSS (custom), JavaScript

---

## ⚙️ Setup Instructions

### 1. Install Python dependencies
```bash
pip install -r requirements.txt
```

### 2. Create PostgreSQL Database
```sql
CREATE DATABASE trinity_db;
```
*(User: postgres, Password: Zen2928@)*

### 3. Run Flask App
```bash
python app.py
```

### 4. Setup Database (run once)
Open your browser and go to:
```
http://localhost:5000/setup_db
```
This will create all tables, the trigger, and seed data.

### 5. Login
```
http://localhost:5000/login
```
**Admin credentials**: admin@trinity.com / admin123

---

## 🗄️ Database Schema

| Table       | Columns |
|-------------|---------|
| House       | house_no (PK), wing |
| Resident    | resident_id, name, email, password, role, house_no |
| Parking     | parking_id, slot_no, house_no |
| Complaint   | complaint_id, resident_id, issue_type, description, status, date_raised |
| Staff       | staff_id, name, role, contact |
| Maintenance | maintenance_id, complaint_id, staff_id, status |
| Notice      | notice_id, title, description, date_posted |

### PostgreSQL Trigger
When a new record is inserted into **Maintenance**, a trigger automatically updates the corresponding **Complaint** status from `Open` → `In Progress`.

---

## 🎯 Features

- **Authentication** — Login, Registration with role-based access
- **Dashboard** — Stats cards, recent complaints, notices, wing overview
- **Residents** — Browse by wing, house detail with occupants & parking
- **Complaints** — Raise (residents) or manage (admin) with status flow
- **Maintenance** — View all maintenance assignments with staff info
- **Notices** — Post (admin) / View (all)
- **Staff** — Directory with add capability for admins
- **Parking** — Slot allocation management
- **Dark/Light Mode** — Persisted in localStorage

---

## 👤 User Roles

| Role      | Access |
|-----------|--------|
| resident/tenant | View notices, raise complaints, view own data |
| secretary/cashier/member | Full admin access — manage complaints, assign staff, post notices |
