# CrimsonFlow – Blood Donor Management System

**Tagline:** *Every Drop Counts, Every Life Matters.*

[![College DBMS Project](https://img.shields.io/badge/Project-College%20DBMS%20Capstone-crimson.svg)](#)
[![Python](https://img.shields.io/badge/Python-3.10%2B-blue.svg)](#)
[![Flask](https://img.shields.io/badge/Flask-3.0%2B-black.svg)](#)
[![MySQL](https://img.shields.io/badge/MySQL-8.0%2B-orange.svg)](#)
[![Bootstrap](https://img.shields.io/badge/Bootstrap-5.3-purple.svg)](#)

CrimsonFlow is a complete, modern, responsive, full-stack Blood Donor Management System designed as an advanced Database Management System (DBMS) college capstone project. It bridges the critical time gap between blood donors and patients during medical emergencies through real-time algorithmic matching based on red blood cell compatibility, verified donor registries, and hospital-confirmed donation tracking.

---

## Table of Contents

1. [Features & Capabilities](#features--capabilities)
2. [Technology Stack](#technology-stack)
3. [System Architecture](#system-architecture)
4. [Database Design & Normalization](#database-design--normalization)
5. [Blood Group Compatibility Matrix](#blood-group-compatibility-matrix)
6. [macOS Installation & Execution Guide](#macos-installation--execution-guide)
7. [Demo Accounts](#demo-accounts)
8. [REST API Documentation](#rest-api-documentation)
9. [Comprehensive Test Plan (20 Test Scenarios)](#comprehensive-test-plan)
10. [Security & Privacy Implementation](#security--privacy-implementation)

---

## 1. Features & Capabilities

### Three Dedicated Roles

1. **Donor Portal:**
   - Registration with blood group, age (18–65), location (city and area), and contact privacy consent.
   - Interactive availability toggle (Available vs. Unavailable).
   - Real-time matching blood requests based on medical compatibility.
   - 1-click Accept / Decline requests with optional arrival notes.
   - Response history and verified hospital donation tracking.
   - Profile management and secure password change.
   - Notification alerts for urgent matches and verification status updates.

2. **Requester Portal:**
   - Submit emergency blood requests specifying patient name, blood group, required units, hospital name, location, contact number, date, and emergency level (Low, Medium, High, Critical).
   - Live matching indicator calculating compatible donor blood groups.
   - Interactive 5-stage progress stepper: *Submitted &rarr; Donors Notified &rarr; Donor Accepted &rarr; In Progress &rarr; Donation Completed*.
   - View accepting donors with their consented contact phone number and email.
   - Cancel pending requests.

3. **Admin Management Portal:**
   - Comprehensive KPI dashboard (Total Users, Total Donors, Verified Donors, Pending Verifications, Total Requests, Pending Requests, Completed Requests, Total Units Donated).
   - 4 Dynamic **Chart.js** charts:
     - Blood Group Distribution (Doughnut)
     - Request Status Distribution (Pie)
     - Monthly Blood Requests (Bar)
     - Donor Registrations Trend (Line)
   - User Management: Search, filter, and activate/suspend user accounts.
   - Donor Verification: Review, approve (verify), or reject donor applications.
   - Request Management: Monitor request lifecycles and record confirmed donations.
   - Confirmed Donations Registry with print/export summary.
   - Analytics reports (top hospitals, donor density by city, fulfillment rates).
   - System-wide activity audit trail logs.

---

## 2. Technology Stack

### Frontend
- **HTML5 & CSS3** (Custom Crimson health-themed styling, variables, modern card UI)
- **JavaScript (ES6+)** with Fetch API (Modular architecture: `config.js`, `api.js`, `auth.js`, `validation.js`, `charts.js`, role controllers)
- **Bootstrap 5.3 & Bootstrap Icons**
- **Chart.js 4.4** for administrative analytics

### Backend
- **Python 3.10+**
- **Flask 3.0** (REST API architecture with Blueprints)
- **Flask-SQLAlchemy 3.1** (ORM with normalized relationships and constraints)
- **Flask-Bcrypt 1.0** (Password hashing with salt)
- **Flask-JWT-Extended 4.6** (JWT Bearer tokens and cookie authentication)
- **Flask-CORS 4.0** (Configured for cross-origin local development)
- **Flask-Migrate 4.0** (Alembic database migrations)
- **Flask-Limiter 3.7** (Rate limiting on authentication endpoints)
- **email-validator 2.2**
- **python-dotenv 1.0**

### Database
- **MySQL 8.0+** (`blood_donor_db`) with InnoDB engine, utf8mb4 collation, and foreign key cascades/restrictions
- **PyMySQL 1.1** driver

---

## 3. System Architecture

```
                                  +-----------------------------+
                                  |   Web Browser (Port 5500)   |
                                  |     VS Code Live Server     |
                                  +--------------+--------------+
                                                 |
                                     Fetch API (JSON + Bearer)
                                                 |
                                                 v
                                  +-----------------------------+
                                  |     Flask Backend API       |
                                  |    http://127.0.0.1:5000    |
                                  +--------------+--------------+
                                                 |
                   +-----------------------------+-----------------------------+
                   |                             |                             |
                   v                             v                             v
           +---------------+             +---------------+             +---------------+
           | Auth & JWT    |             | Matching Svc  |             |  Report Svc   |
           | Blueprints    |             | Red Blood Cell|             |  KPIs & Charts|
           +---------------+             +---------------+             +---------------+
                                                 |
                                         SQLAlchemy ORM
                                                 |
                                                 v
                                  +-----------------------------+
                                  |       MySQL 8.0 Database    |
                                  |       `blood_donor_db`      |
                                  +-----------------------------+
```

---

## 4. Database Design & Normalization

The database `blood_donor_db` is normalized up to Third Normal Form (3NF) to eliminate data redundancy and ensure referential integrity.

### Tables Summary

| Table | Primary Key | Foreign Keys | Purpose |
|---|---|---|---|
| `users` | `id` | None | Base account table for all users (donors, requesters, admins) with bcrypt hash |
| `donors` | `id` | `user_id` &rarr; `users(id)` ON DELETE CASCADE | Extended medical, location, availability, and verification status for donors |
| `blood_requests` | `id` | `requester_id` &rarr; `users(id)` ON DELETE RESTRICT | Emergency blood requirements raised by patients/requesters |
| `donor_responses` | `id` | `request_id` &rarr; `blood_requests(id)`, `donor_id` &rarr; `donors(id)` | Individual donor responses (Accepted / Rejected) with unique constraint |
| `donations` | `id` | `request_id` &rarr; `blood_requests(id)`, `donor_id` &rarr; `donors(id)`, `verified_by` &rarr; `users(id)` | Confirmed, hospital-verified blood donation records |
| `admin` | `id` | `user_id` &rarr; `users(id)` ON DELETE CASCADE | Administrative privileges and permission tiers |
| `notifications` | `id` | `user_id` &rarr; `users(id)` ON DELETE CASCADE | Real-time user match notifications and status change alerts |
| `activity_logs` | `id` | `user_id` &rarr; `users(id)` ON DELETE SET NULL | System-wide audit log for compliance and operational tracking |

---

## 5. Blood Group Compatibility Matrix

CrimsonFlow implements standard clinical Red Blood Cell compatibility:

| Recipient Blood Group | Compatible Donor Blood Groups (Can Receive From) | Universal Classification |
|---|---|---|
| **O-** | O- | Can only receive O- (Universal Red Cell Donor) |
| **O+** | O+, O- | Can receive O+ and O- |
| **A-** | A-, O- | Can receive A- and O- |
| **A+** | A+, A-, O+, O- | Can receive A and O variants |
| **B-** | B-, O- | Can receive B- and O- |
| **B+** | B+, B-, O+, O- | Can receive B and O variants |
| **AB-** | AB-, A-, B-, O- | Can receive all Rh-negative blood types |
| **AB+** | **All 8 Blood Types** (A+, A-, B+, B-, AB+, AB-, O+, O-) | **Universal Red Cell Recipient** |

> **Important Medical Notice:** Compatibility suggestions generated by CrimsonFlow are strictly for logistical coordination. Final eligibility and blood compatibility must be confirmed by qualified medical staff via clinical cross-matching before transfusion.

---

## 6. macOS Installation & Execution Guide

Follow these exact terminal steps on your Mac.

### Step 1: Install Python 3 & MySQL Server
If not already installed via Homebrew:
```bash
# Install Homebrew (if not already installed)
/bin/bash -c "$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)"

# Install Python and MySQL
brew install python mysql

# Start MySQL Server
brew services start mysql
```

### Step 2: Create the MySQL Database
Log into MySQL using terminal:
```bash
mysql -u root -p
```
*(Enter your MySQL root password, e.g., `system123`)*

Execute the database creation and schema:
```sql
CREATE DATABASE IF NOT EXISTS blood_donor_db CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
EXIT;
```
Alternatively, import the complete schema directly from terminal:
```bash
mysql -u root -p blood_donor_db < /Users/mounica/Desktop/CrimsonFlow/backend/schema.sql
```

### Step 3: Open Project in VS Code
Open the project directory in VS Code:
```bash
cd /Users/mounica/Desktop/CrimsonFlow
code .
```

### Step 4: Set Up Python Virtual Environment & Install Dependencies
Open the VS Code Terminal (`Ctrl + ~` or `Terminal -> New Terminal`):
```bash
cd backend
python3 -m venv venv
source venv/bin/activate
pip install --upgrade pip
pip install -r requirements.txt
```

### Step 5: Verify `.env` Configuration
The file `backend/.env` is already pre-configured with your database credentials:
```ini
FLASK_APP=run.py
FLASK_ENV=development

SECRET_KEY=bbf6ece4f4ea250b09f0a8d1456b2ef8f5e39ecb6ea7aa229c8b3d427da7ef47
JWT_SECRET_KEY=df56a984bb9c3a4122c79cc5ea4dc38adfc8e82506ca49dccfb7b6a4e7488c88

DB_HOST=localhost
DB_PORT=3306
DB_NAME=blood_donor_db
DB_USER=root
DB_PASSWORD=system123

CORS_ORIGINS=http://127.0.0.1:5500,http://localhost:5500

FRONTEND_URL=http://127.0.0.1:5500

ADMIN_NAME=CrimsonFlow Admin
ADMIN_EMAIL=admin@example.com
ADMIN_PASSWORD=system123
```

### Step 6: Seed Database with Demonstration Records
With the virtual environment active, run the seed script:
```bash
python -m app.seed
```
*This populates verified donors for all 8 blood groups, requesters, emergency requests, donor responses, notifications, and donation records.*

### Step 7: Start the Flask Backend Server
```bash
python run.py
```
The backend will launch at:
`http://127.0.0.1:5000`

### Step 8: Start the Frontend with VS Code Live Server
1. In VS Code, install the extension **"Live Server"** by *Ritwick Dey* (Extension ID: `ritwickdey.liveserver`).
2. In the file explorer, right-click on `frontend/index.html`.
3. Click **"Open with Live Server"**.
4. Your browser will automatically open:
   `http://127.0.0.1:5500/frontend/index.html`

---

## 7. Demo Accounts

For grading, demonstration, and evaluation, use these pre-seeded accounts:

| Role | Email | Password | Details |
|---|---|---|---|
| **Administrator** | `admin@example.com` | `system123` | Full administrative access, verification controls, charts, and audit trail |
| **Donor (A+)** | `donor@example.com` | `password123` | Marcus Vance &bull; Verified & Available &bull; Boston |
| **Donor (B+)** | `carlos.mendez@example.com` | `password123` | Carlos Mendez &bull; Responded to emergency request |
| **Donor (O-)** | `maria.gonzalez@example.com` | `password123` | Maria Gonzalez &bull; Universal Donor &bull; New York |
| **Requester** | `requester@example.com` | `password123` | Rachel Green &bull; Has active emergency requests |

*(The Sign In page at `/frontend/login.html` includes 1-click autofill buttons for Admin, Donor, and Requester!)*

---

## 8. REST API Documentation

All routes return standardized JSON payloads:
`{ "success": true, "status_code": 200, "data": { ... }, "message": "..." }`

### Authentication (`/api/auth`)
- `POST /api/auth/register` &ndash; Register new user (`donor` with medical info or `requester`).
- `POST /api/auth/login` &ndash; Authenticate with email and password, returns JWT token.
- `POST /api/auth/logout` &ndash; Invalidate user session.
- `GET /api/auth/profile` &ndash; Retrieve authenticated user profile.
- `PUT /api/auth/change-password` &ndash; Change password verifying current password.

### Donors (`/api/donors`)
- `GET /api/donors/search?blood_group=...&city=...` &ndash; Public search (only verified, available donors with privacy consent).
- `GET /api/donors` &ndash; Admin list of all donors with verification status and filters.
- `GET /api/donors/<id>` &ndash; Retrieve donor details.
- `PUT /api/donors/<id>` &ndash; Edit profile (only self or admin).
- `PUT /api/donors/availability` &ndash; Donor toggles availability status.
- `GET /api/donors/my-requests` &ndash; Matching blood requests based on donor blood group.
- `GET /api/donors/history` &ndash; Donor response history and verified completed donations.

### Blood Requests (`/api/requests`)
- `POST /api/requests` &ndash; Requester submits blood request (automatically matches compatible donors and dispatches alerts).
- `GET /api/requests` &ndash; List blood requests with blood group/status filters.
- `GET /api/requests/<id>` &ndash; Request details and donor responses.
- `PUT /api/requests/<id>/status` &ndash; Requester can cancel; Admin can transition to any valid status.
- `DELETE /api/requests/<id>` &ndash; Cancel pending request.
- `GET /api/requests/my-requests` &ndash; Requester's submitted requests.
- `GET /api/requests/public-stats` &ndash; Public statistics for landing page.

### Donor Responses (`/api/responses`)
- `POST /api/responses` &ndash; Donor accepts or rejects request. *(Does NOT auto-complete the request).*
- `GET /api/responses` &ndash; Retrieve responses for a request or donor.

### Admin (`/api/admin`)
- `GET /api/admin/dashboard` &ndash; High-level KPIs and Chart.js datasets.
- `GET /api/admin/users` &ndash; All registered users directory with role filters and search.
- `PUT /api/admin/users/<id>/status` &ndash; Activate or suspend user account.
- `GET /api/admin/donors` &ndash; Donors verification management.
- `PUT /api/admin/donors/<id>/verify` &ndash; Verify (`Verified`) or reject (`Rejected`) donor.
- `GET /api/admin/requests` &ndash; All blood requests with responder breakdown.
- `GET /api/admin/donations` &ndash; Confirmed completed donations registry.
- `POST /api/admin/donations` &ndash; Confirm donation completion and update request to Completed.
- `GET /api/admin/reports` &ndash; Analytical report with top hospitals and donor density.
- `GET /api/admin/activity-logs` &ndash; Audit trail of all administrative and operational actions.

---

## 9. Comprehensive Test Plan

All 20 test scenarios outlined in project specifications can be verified:

1. **Donor Registration:** Register via `/frontend/register.html?role=donor` with valid age (18–65) and blood group. Check database entry in `donors` table with `status='Pending'`.
2. **Requester Registration:** Register via `/frontend/register.html?role=requester`.
3. **Login & Logout:** Sign in via `/frontend/login.html` using quick-fill pills. Sign out clears JWT token and redirects to login.
4. **Invalid Password Handling:** Attempt login with wrong password; verify error toast: *"Invalid email address or password."*
5. **Duplicate Email Prevention:** Try registering with `admin@example.com`; verify rejection: *"An account with this email address already exists."*
6. **Donor Profile Editing:** On `/frontend/donor/profile.html`, edit area or phone number and save; verify database update.
7. **Donor Availability Toggle:** On Donor Dashboard, toggle switch from Available to Unavailable; check `/api/donors/search` excludes the donor.
8. **Blood Group Filtering:** On `/frontend/find-donors.html`, select `O-`; only O- donors appear.
9. **City & Area Filtering:** Filter donors by city `Boston`; only donors located in Boston are displayed.
10. **Blood Request Submission:** On `/frontend/requester/create-request.html`, submit a request for `B+` blood. Verify notification record created for compatible donors (`B+`, `B-`, `O+`, `O-`).
11. **Donor Accept & Decline:** Log in as donor Carlos Mendez; view matching request on `/frontend/donor/requests.html`; click **Accept**.
12. **Request Tracking:** As requester, open `/frontend/requester/track-request.html?id=...`; see donor response with Carlos's consented phone number.
13. **Request Cancellation:** Requester clicks **Cancel Request**; status changes to `Cancelled`.
14. **Admin Donor Verification:** Log in as admin; open `/frontend/admin/donors.html`; click **Approve** on pending donor Sarah Jenkins; status turns `Verified`.
15. **Admin User Management:** On `/frontend/admin/users.html`, click **Suspend** on a user account; user is blocked from logging in with 403 Forbidden.
16. **Donation Confirmation:** Admin opens `/frontend/admin/requests.html`, clicks **Record Donation** on an in-progress request, selects donor, and confirms; status changes to `Completed` and record appears in `donations` table.
17. **Donation History:** Donor visits `/frontend/donor/history.html` and sees confirmed donation certificate record.
18. **Notifications:** Verify unread badge increments and notification list displays match alerts and completion messages.
19. **Dashboard Charts:** Admin Dashboard loads 4 Chart.js charts populated with live MySQL aggregates.
20. **Role-Based Authorization:** Attempt to access `/frontend/admin/dashboard.html` while logged in as donor; verify access denied toast and automatic redirect to donor dashboard.

---

## 10. Security & Privacy Implementation

- **Password Hashing:** Passwords are never stored in plain-text; hashed using `Flask-Bcrypt` with cryptographic salt.
- **JWT Authentication:** Secure stateless Bearer tokens with 7-day expiration and automated 401 handling.
- **Role-Based Access Control (RBAC):** Decorators `@admin_required`, `@donor_required`, and `@requester_required` strictly enforce authorization boundaries on every backend route.
- **Patient Privacy Protection:** Private patient names and contact numbers are masked for unauthenticated viewers and requesters who do not own the request.
- **Donor Contact Consent:** Donors control whether their phone number is shared with requesters upon accepting a match.
- **SQL Injection Defense:** All queries run through SQLAlchemy ORM parameter binding.
- **Rate Limiting:** `Flask-Limiter` protects authentication routes from brute force attacks.
- **Audit Trail:** Critical operations are logged to the `activity_logs` table.
- **Environment Isolation:** Secrets and database passwords are kept in `.env` and omitted from version control via `.gitignore`.
