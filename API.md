# API Reference

Base URL: `/api`

## Authentication

POST `/auth/register`

POST `/auth/login`

GET `/auth/me`

## Dashboards

GET `/hr/dashboard` — HR only

GET `/manager/dashboard` — Manager only

GET `/employee/dashboard` — authenticated employee

## HR Payroll

GET `/hr/payroll`

POST `/hr/payroll/periods`

GET `/hr/payroll/periods/{period_id}`

POST `/hr/payroll/periods/{period_id}/calculate`

POST `/hr/payroll/periods/{period_id}/process`

GET `/hr/payroll/records/{record_id}`

## Employee Payroll

GET `/employee/payroll`

GET `/employee/payroll/{record_id}`

GET `/employee/payslips/{payslip_id}` — PDF, ownership checked

## Salary

Salary creation/update is represented by the database model and can be extended with dedicated HR CRUD endpoints in a production version. For the interview demo, seed data supplies effective-dated salary structures.

All protected endpoints require `Authorization: Bearer <JWT>`.

## Salary management (HR only)

GET `/hr/salaries`

POST `/hr/employees/{employee_id}/salary`

PUT `/hr/employees/{employee_id}/salary/{salary_id}`
