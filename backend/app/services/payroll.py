from datetime import datetime, date
from decimal import Decimal, ROUND_HALF_UP
from ..extensions import db
from ..models import Employee, SalaryStructure, PayrollPeriod, PayrollRecord, PayrollEarning, PayrollDeduction, Payslip

D = Decimal

def money(value):
    return D(str(value or 0)).quantize(D('0.01'), rounding=ROUND_HALF_UP)

def applicable_salary(employee, period_start, period_end):
    structures = SalaryStructure.query.filter_by(employee_id=employee.id).all()
    candidates = [s for s in structures if s.effective_from <= period_end and (s.effective_to is None or s.effective_to >= period_start)]
    if not candidates:
        return None
    candidates.sort(key=lambda s: s.effective_from, reverse=True)
    return candidates[0]

def calculate_period(period):
    period.status = 'CALCULATING'
    db.session.flush()
    period.records.clear()
    employees = Employee.query.filter_by(employment_status='ACTIVE').order_by(Employee.employee_code).all()
    errors = []
    for employee in employees:
        salary = applicable_salary(employee, period.start_date, period.end_date)
        if not salary:
            record = PayrollRecord(period=period, employee=employee, status='ERROR', error_message='Salary structure missing for this payroll period.')
            period.records.append(record)
            errors.append(record)
            continue
        values = [salary.basic_salary, salary.housing_allowance, salary.transport_allowance, salary.other_allowance]
        if any(v is None or D(str(v)) < 0 for v in values):
            record = PayrollRecord(period=period, employee=employee, status='ERROR', error_message='Salary structure contains an invalid negative or missing amount.')
            period.records.append(record)
            errors.append(record)
            continue
        basic = money(salary.basic_salary)
        housing = money(salary.housing_allowance)
        transport = money(salary.transport_allowance)
        other = money(salary.other_allowance)
        gross = money(basic + housing + transport + other)
        tax = money(gross * D('0.06'))
        insurance = money(gross * D('0.01'))
        total = money(tax + insurance)
        net = money(gross - total)
        record = PayrollRecord(period=period, employee=employee, basic_salary=basic, gross_salary=gross, total_deductions=total, tax_amount=tax, net_salary=net, status='CALCULATED')
        record.earnings = [
            PayrollEarning(earning_type='Basic Salary', amount=basic),
            PayrollEarning(earning_type='Housing Allowance', amount=housing),
            PayrollEarning(earning_type='Transport Allowance', amount=transport),
            PayrollEarning(earning_type='Other Allowance', amount=other),
        ]
        record.deductions = [
            PayrollDeduction(deduction_type='Tax (illustrative)', amount=tax),
            PayrollDeduction(deduction_type='Insurance (illustrative)', amount=insurance),
        ]
        period.records.append(record)
    period.status = 'CALCULATED'
    db.session.flush()
    return errors

def process_period(period):
    if period.status not in ('CALCULATED', 'UNDER_REVIEW'):
        raise ValueError('Payroll must be calculated before it can be processed.')
    errors = [r for r in period.records if r.status == 'ERROR']
    if errors:
        raise ValueError(f'Cannot process payroll while {len(errors)} record(s) contain errors.')
    now = datetime.utcnow()
    for record in period.records:
        record.status = 'PROCESSED'
        record.processed_at = now
        if not record.payslip:
            record.payslip = Payslip(payslip_number=f'PAY-{period.start_date.strftime("%Y%m")}-{record.employee.employee_code}')
    period.status = 'PROCESSED'
    period.processed_at = now
    db.session.flush()
