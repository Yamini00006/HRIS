import re
from datetime import date
from decimal import Decimal, InvalidOperation

NAME_RE = re.compile(r'^[A-Za-z]+(?: [A-Za-z]+)*$')
EMAIL_RE = re.compile(r'^[^\s@]+@[^\s@]+\.[^\s@]+$')
EMPLOYEE_CODE_RE = re.compile(r'^[A-Za-z0-9_-]{2,30}$')
PERIOD_NAME_RE = re.compile(r'^[A-Za-z0-9][A-Za-z0-9 ._-]{0,49}$')


def required_text(value, label, max_length=120):
    value = str(value or '').strip()
    if not value:
        raise ValueError(f'{label} is required.')
    if len(value) > max_length:
        raise ValueError(f'{label} must be {max_length} characters or fewer.')
    return value


def validate_name(value, label='Name'):
    value = required_text(value, label, 120)
    if not NAME_RE.fullmatch(value):
        raise ValueError(f'{label} can contain alphabetic characters and single spaces only.')
    return value


def validate_email(value):
    value = required_text(value, 'Email', 120).lower()
    if not EMAIL_RE.fullmatch(value):
        raise ValueError('Enter a valid email address.')
    return value


def validate_employee_code(value):
    value = required_text(value, 'Employee code', 30)
    if not EMPLOYEE_CODE_RE.fullmatch(value):
        raise ValueError('Employee code may contain only letters, numbers, underscores and hyphens.')
    return value


def validate_period_name(value):
    value = required_text(value, 'Period name', 50)
    if not PERIOD_NAME_RE.fullmatch(value):
        raise ValueError('Period name may contain letters, numbers, spaces, dots, underscores and hyphens only.')
    return value


def parse_date(value, label='Date'):
    try:
        return date.fromisoformat(str(value or ''))
    except ValueError:
        raise ValueError(f'{label} must be in YYYY-MM-DD format.')


def parse_non_negative_money(value, label):
    try:
        amount = Decimal(str(value))
    except (InvalidOperation, ValueError, TypeError):
        raise ValueError(f'{label} must be a valid number.')
    if not amount.is_finite():
        raise ValueError(f'{label} must be a valid number.')
    if amount < 0:
        raise ValueError(f'{label} cannot be negative.')
    if amount > Decimal('9999999999.99'):
        raise ValueError(f'{label} is too large.')
    return amount.quantize(Decimal('0.01'))
