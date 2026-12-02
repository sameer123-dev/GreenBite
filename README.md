# GreenBite — Smart Surplus Food Redistribution Platform

A Flask + SQLite web prototype connecting surplus-food donors with NGOs for collection requests and redistribution tracking.

## Features
- Role-based registration and login: Donor, NGO, Admin
- Donor dashboard and donation listing form
- NGO dashboard with available donations and collection requests
- Donor review of requests (accept/reject)
- Donation status lifecycle: Available → Requested → Picked Up → Completed
- Admin overview and user directory
- Sample data and demo accounts for immediate evaluation

## Run locally

```bash
python -m venv .venv
# Windows: .venv\\Scripts\\activate
# macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
python app.py
```

Open http://127.0.0.1:5000

## Demo accounts
All three demo accounts use password `GreenBite123!`:
- Admin: `admin@greenbite.demo`
- Donor: `donor@greenbite.demo`
- NGO: `ngo@greenbite.demo`

The database is created automatically on first run. Demo data is seeded only when the donations table is empty.

## Important prototype notes
- This is an academic prototype, not a live food-safety or logistics service.
- Pickup, food quality, allergen information, identity verification, notifications and real-world delivery are not independently verified or integrated.
- Do not enter real personal or sensitive information into the demo.
- Change `GREENBITE_SECRET` before deployment and use HTTPS, CSRF protection, stronger validation, backups and production hosting before public use.
