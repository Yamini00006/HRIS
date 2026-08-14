from datetime import datetime
from decimal import Decimal
from ..extensions import db

class User(db.Model):
    __tablename__ = 'users'
    id = db.Column(db.Integer, primary_key=True)
    email = db.Column(db.String(120), unique=True, nullable=False, index=True)
    password_hash = db.Column(db.String(255), nullable=False)
    role = db.Column(db.String(20), nullable=False)
    is_active = db.Column(db.Boolean, default=True, nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)
    employee = db.relationship('Employee', back_populates='user', uselist=False)

class Employee(db.Model):
    __tablename__ = 'employees'
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), unique=True, nullable=False)
    employee_code = db.Column(db.String(30), unique=True, nullable=False, index=True)
    full_name = db.Column(db.String(120), nullable=False)
    department = db.Column(db.String(80), nullable=False)
    designation = db.Column(db.String(100), nullable=False)
    manager_id = db.Column(db.Integer, db.ForeignKey('employees.id'), nullable=True)
    joining_date = db.Column(db.Date, nullable=False)
    employment_status = db.Column(db.String(30), default='ACTIVE', nullable=False)
    user = db.relationship('User', back_populates='employee')
    manager = db.relationship('Employee', remote_side=[id], backref='team')
    salary_structures = db.relationship('SalaryStructure', back_populates='employee', cascade='all, delete-orphan')
    payroll_records = db.relationship('PayrollRecord', back_populates='employee')

class SalaryStructure(db.Model):
    __tablename__ = 'salary_structures'
    id = db.Column(db.Integer, primary_key=True)
    employee_id = db.Column(db.Integer, db.ForeignKey('employees.id'), nullable=False, index=True)
    basic_salary = db.Column(db.Numeric(12,2), nullable=False)
    housing_allowance = db.Column(db.Numeric(12,2), default=0, nullable=False)
    transport_allowance = db.Column(db.Numeric(12,2), default=0, nullable=False)
    other_allowance = db.Column(db.Numeric(12,2), default=0, nullable=False)
    effective_from = db.Column(db.Date, nullable=False)
    effective_to = db.Column(db.Date, nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)
    employee = db.relationship('Employee', back_populates='salary_structures')

class PayrollPeriod(db.Model):
    __tablename__ = 'payroll_periods'
    id = db.Column(db.Integer, primary_key=True)
    period_name = db.Column(db.String(50), nullable=False)
    start_date = db.Column(db.Date, nullable=False)
    end_date = db.Column(db.Date, nullable=False)
    status = db.Column(db.String(30), default='DRAFT', nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)
    processed_at = db.Column(db.DateTime, nullable=True)
    records = db.relationship('PayrollRecord', back_populates='period', cascade='all, delete-orphan')

class PayrollRecord(db.Model):
    __tablename__ = 'payroll_records'
    id = db.Column(db.Integer, primary_key=True)
    payroll_period_id = db.Column(db.Integer, db.ForeignKey('payroll_periods.id'), nullable=False)
    employee_id = db.Column(db.Integer, db.ForeignKey('employees.id'), nullable=False)
    basic_salary = db.Column(db.Numeric(12,2), default=0, nullable=False)
    gross_salary = db.Column(db.Numeric(12,2), default=0, nullable=False)
    total_deductions = db.Column(db.Numeric(12,2), default=0, nullable=False)
    tax_amount = db.Column(db.Numeric(12,2), default=0, nullable=False)
    net_salary = db.Column(db.Numeric(12,2), default=0, nullable=False)
    status = db.Column(db.String(30), default='CALCULATED', nullable=False)
    error_message = db.Column(db.String(255), nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)
    processed_at = db.Column(db.DateTime, nullable=True)
    period = db.relationship('PayrollPeriod', back_populates='records')
    employee = db.relationship('Employee', back_populates='payroll_records')
    earnings = db.relationship('PayrollEarning', back_populates='record', cascade='all, delete-orphan')
    deductions = db.relationship('PayrollDeduction', back_populates='record', cascade='all, delete-orphan')
    payslip = db.relationship('Payslip', back_populates='record', uselist=False, cascade='all, delete-orphan')
    __table_args__ = (db.UniqueConstraint('payroll_period_id', 'employee_id', name='uq_period_employee'),)

class PayrollEarning(db.Model):
    __tablename__ = 'payroll_earnings'
    id = db.Column(db.Integer, primary_key=True)
    payroll_record_id = db.Column(db.Integer, db.ForeignKey('payroll_records.id'), nullable=False)
    earning_type = db.Column(db.String(80), nullable=False)
    amount = db.Column(db.Numeric(12,2), nullable=False)
    description = db.Column(db.String(255))
    record = db.relationship('PayrollRecord', back_populates='earnings')

class PayrollDeduction(db.Model):
    __tablename__ = 'payroll_deductions'
    id = db.Column(db.Integer, primary_key=True)
    payroll_record_id = db.Column(db.Integer, db.ForeignKey('payroll_records.id'), nullable=False)
    deduction_type = db.Column(db.String(80), nullable=False)
    amount = db.Column(db.Numeric(12,2), nullable=False)
    description = db.Column(db.String(255))
    record = db.relationship('PayrollRecord', back_populates='deductions')

class Payslip(db.Model):
    __tablename__ = 'payslips'
    id = db.Column(db.Integer, primary_key=True)
    payroll_record_id = db.Column(db.Integer, db.ForeignKey('payroll_records.id'), unique=True, nullable=False)
    payslip_number = db.Column(db.String(80), unique=True, nullable=False)
    generated_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)
    record = db.relationship('PayrollRecord', back_populates='payslip')

class AuditLog(db.Model):
    __tablename__ = 'audit_logs'
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=True)
    action = db.Column(db.String(100), nullable=False)
    entity_type = db.Column(db.String(80), nullable=False)
    entity_id = db.Column(db.Integer, nullable=True)
    timestamp = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)
    details = db.Column(db.Text, nullable=True)
