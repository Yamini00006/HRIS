# HRIS One — Payroll Management Prototype

Interview assignment implementation for Problem 2. The HRIS product contains Leave Management, Payroll, Performance Reviews, Recruitment, and Employee Directory. **Payroll is the only feature implemented end-to-end**; the other modules are represented in role-specific dashboards and show a planned-module state when opened.

## Stack
- Frontend: React + Vite + Tailwind-style CSS + React Router + Axios + Lucide
- Backend: Python + Flask + Flask-SQLAlchemy + JWT
- Database: SQLite
- Payslips: ReportLab PDF

## Roles
- HR: organization-wide payroll management
- Manager: team-focused dashboard; no individual salary amounts
- Employee: own payroll history and payslips only

## Payroll lifecycle
DRAFT → CALCULATING → CALCULATED → UNDER_REVIEW → PROCESSED → CLOSED

Payroll calculation runs on the backend. Illustrative deductions are used; this is not a statutory Indian payroll engine.

## Demo credentials
Password for all demo accounts: `Demo@123`
- HR: `hr@example.com`
- Manager: `manager@example.com`
- Employee: `employee4@example.com`

## Run backend
From `backend/`:
1. Create and activate a Python virtual environment.
2. `pip install -r requirements.txt`
3. `python seed.py`
4. `python run.py`

Backend runs at `http://127.0.0.1:5000`.

## Run frontend
From `frontend/`:
1. `npm install`
2. `npm run dev`

Frontend runs at `http://127.0.0.1:5173`.

Optional `.env` in frontend:
`VITE_API_URL=http://127.0.0.1:5000/api`

## Demo flow
1. Login as HR.
2. Open Payroll.
3. Open the seeded July 2026 draft period.
4. Calculate payroll.
5. Review records and any errors.
6. Process payroll.
7. Sign out.
8. Login as employee4@example.com.
9. Open My Payroll and view the processed record.
10. Download the generated payslip PDF.

## Business rules
- Salary structures are effective-dated.
- Payroll periods cannot overlap.
- Negative salary components are rejected.
- Missing salary structures create blocking payroll errors.
- Processed/closed payroll cannot be recalculated.
- Payroll cannot be processed while blocking errors exist.
- Employee payroll access is ownership-checked on the backend.
- Manager salary amounts are not exposed.

## Scope limitation
The non-payroll HRIS modules are intentionally represented but not implemented because Problem 2 asks the candidate to select one feature.
