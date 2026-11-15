# CrimsonFlow – Frontend

**Tagline:** Every Drop Counts, Every Life Matters.

This directory contains the complete HTML5, CSS3, JavaScript, and Bootstrap 5 responsive web application for CrimsonFlow.

## Directory Structure

```
frontend/
├── index.html                   # Professional Landing Page with live backend stats
├── about.html                   # About CrimsonFlow & Blood Compatibility Matrix
├── find-donors.html             # Public search for verified, available donors
├── become-donor.html            # Donor eligibility guidelines & FAQs
├── contact.html                 # Emergency helpline & contact form
├── login.html                   # Sign in with 1-click demo credential autofill
├── register.html                # Donor and Requester registration
│
├── donor/                       # Donor Portal
│   ├── dashboard.html           # Donor summary cards & matching requests
│   ├── profile.html             # Profile management & password change
│   ├── requests.html            # Matching blood requests (Accept / Decline)
│   ├── history.html             # Response & confirmed donation history
│   └── notifications.html       # Donor notifications & match alerts
│
├── requester/                   # Requester Portal
│   ├── dashboard.html           # Requester summary cards & recent requests
│   ├── create-request.html      # Submit blood request with live matching preview
│   ├── my-requests.html         # List of raised blood requests
│   ├── track-request.html       # Visual 5-step progress tracker & donor contacts
│   └── notifications.html       # Requester alerts when donors accept
│
├── admin/                       # Admin Portal
│   ├── dashboard.html           # KPI statistics & 4 Chart.js analytics charts
│   ├── users.html               # User directory with account activation/suspension
│   ├── donors.html              # Donor verification approval and rejection
│   ├── requests.html            # Blood requests manager & donation recording
│   ├── donations.html           # Verified donation history & summary print
│   ├── reports.html             # Analytics, top hospitals & fulfillment rates
│   └── activity-logs.html       # System-wide audit trail
│
└── assets/
    ├── css/                     # Custom styles, Crimson theme, dashboard, responsive
    ├── js/                      # Modular API client, auth guards, charts, role logic
    └── images/                  # CrimsonFlow logo SVG and PNG assets
```

## Running the Frontend with VS Code Live Server

1. Open the `CrimsonFlow` project folder in **VS Code**.
2. Install the **Live Server** extension by Ritwick Dey if not already installed.
3. Right-click on `frontend/index.html` and select **"Open with Live Server"**.
4. The frontend will launch at:
   ```
   http://127.0.0.1:5500/frontend/index.html
   ```
5. Ensure the Flask backend is running on `http://127.0.0.1:5000` to serve API requests and dynamic data.
