from decimal import Decimal
from flask import Blueprint, jsonify
from ..utils.auth import login_required
from ..models import Employee, PayrollPeriod, PayrollRecord

dashboard_bp = Blueprint('dashboard', __name__)

def money(v): return float(Decimal(str(v or 0)))

@dashboard_bp.get('/employee/dashboard')
@login_required
def employee_dashboard(user):
    if not user.employee: return jsonify({'error':'Employee profile not found'}), 404
    e = user.employee
    latest = PayrollPeriod.query.order_by(PayrollPeriod.start_date.desc()).first()
    record = PayrollRecord.query.filter_by(employee_id=e.id).join(PayrollPeriod).order_by(PayrollPeriod.start_date.desc()).first()
    return jsonify({'employee': {'name':e.full_name,'code':e.employee_code,'department':e.department,'designation':e.designation}, 'leave': {'balance':12,'pending':1}, 'performance': {'status':'Review due Aug 25'}, 'recruitment': {'opportunities':3}, 'directory': {'employees': Employee.query.count()}, 'payroll': None if not record else {'period': record.period.period_name,'net_salary': money(record.net_salary),'status': 'Paid' if record.status=='PROCESSED' else 'Processing'}})

@dashboard_bp.get('/hr/dashboard')
@login_required
def hr_dashboard(user):
    if user.role != 'HR': return jsonify({'error':'Forbidden'}), 403
    periods = PayrollPeriod.query.order_by(PayrollPeriod.start_date.desc()).all()
    latest = periods[0] if periods else None
    records = latest.records if latest else []
    return jsonify({'workforce': {'employees':Employee.query.count(),'new_joiners':8,'on_leave':24}, 'leave': {'pending':18}, 'performance': {'completion':78}, 'recruitment': {'open_positions':7}, 'directory': {'employees':Employee.query.count()}, 'payroll': None if not latest else {'period':latest.period_name,'status':latest.status,'employees':len(records),'gross':money(sum((r.gross_salary or 0) for r in records)),'deductions':money(sum((r.total_deductions or 0) for r in records)),'net':money(sum((r.net_salary or 0) for r in records))}})

@dashboard_bp.get('/manager/dashboard')
@login_required
def manager_dashboard(user):
    if user.role != 'MANAGER': return jsonify({'error':'Forbidden'}), 403
    team = Employee.query.filter_by(manager_id=user.employee.id if user.employee else -1).all()
    latest = PayrollPeriod.query.order_by(PayrollPeriod.start_date.desc()).first()
    return jsonify({'team': {'count':len(team),'available':max(0,len(team)-2),'on_leave':2,'remote':0}, 'leave': {'pending':3}, 'performance': {'due':4}, 'recruitment': {'open_positions':2}, 'payroll': {'period':latest.period_name if latest else 'August 2026','status':latest.status if latest else 'Pending'}})
