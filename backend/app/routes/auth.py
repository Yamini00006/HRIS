from datetime import datetime,date
from flask import Blueprint, request, jsonify, current_app
from ..extensions import db
from ..models import User, Employee
from ..utils.auth import hash_password, verify_password, make_token, login_required
from ..utils.validation import (
    validate_email, validate_name, validate_employee_code, required_text, parse_date
)


auth_bp = Blueprint('auth', __name__)


def serialize_user(user):
    e = user.employee
    return {'id': user.id, 'email': user.email, 'role': user.role, 'employee': ({
        'id': e.id, 'employee_code': e.employee_code, 'full_name': e.full_name,
        'department': e.department, 'designation': e.designation
    } if e else None)}


@auth_bp.post('/register')
def register():
    data = request.get_json(silent=True) or {}
    try:
        full_name = validate_name(data.get('full_name'), 'Full name')
        email = validate_email(data.get('email'))
        password = str(data.get('password', ''))
        confirm = str(data.get('confirm_password', ''))
        if len(password) < 8:
            raise ValueError('Password must be at least 8 characters.')
        if password != confirm:
            raise ValueError('Passwords do not match.')

        role = str(data.get('role', '')).upper().strip()
        if role not in {'HR', 'MANAGER', 'EMPLOYEE'}:
            raise ValueError('Invalid role.')

        department = required_text(data.get('department', 'General'), 'Department', 80)
        designation = required_text(data.get('designation', 'Employee'), 'Designation', 100)
        employee_code = validate_employee_code(data.get('employee_code') or '') if data.get('employee_code') else None
        joining_date = parse_date(data.get('joining_date', '2026-01-01'), 'Joining date')
        establishment = parse_date(current_app.config['COMPANY_ESTABLISHMENT_DATE'], 'Company establishment date')
        if joining_date < establishment:
            raise ValueError(f'Joining date cannot be before the company establishment date ({establishment.isoformat()}).')
    except ValueError as exc:
        return jsonify({'error': str(exc)}), 400

    if User.query.filter_by(email=email).first():
        return jsonify({'error': 'An account with this email already exists.'}), 409

    user = User(email=email, password_hash=hash_password(password), role=role)
    db.session.add(user)
    db.session.flush()

    employee_code = employee_code or f'EMP{user.id:04d}'
    if Employee.query.filter_by(employee_code=employee_code).first():
        db.session.rollback()
        return jsonify({'error': 'Employee code already exists.'}), 409

    e = Employee(
        user_id=user.id,
        employee_code=employee_code,
        full_name=full_name,
        department=department,
        designation=designation,
        joining_date=joining_date,
        employment_status='ACTIVE'
    )
    db.session.add(e)
    db.session.commit()
    return jsonify({'token': make_token(user), 'user': serialize_user(user)}), 201


@auth_bp.post('/login')
def login():
    data = request.get_json(silent=True) or {}
    email = str(data.get('email', '')).strip().lower()
    password = str(data.get('password', ''))
    if not email or not password:
        return jsonify({'error': 'Email and password are required.'}), 400
    try:
        email = validate_email(email)
    except ValueError as exc:
        return jsonify({'error': str(exc)}), 400
    user = User.query.filter_by(email=email).first()
    if not user or not verify_password(user.password_hash, password) or not user.is_active:
        return jsonify({'error': 'Invalid email or password.'}), 401
    return jsonify({'token': make_token(user), 'user': serialize_user(user)})


@auth_bp.get('/me')
@login_required
def me(user):
    return jsonify({'user': serialize_user(user)})
