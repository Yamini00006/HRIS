from flask import Blueprint, request, jsonify, current_app
from ..extensions import db
from ..models import Employee, SalaryStructure, AuditLog
from ..utils.auth import login_required
from ..utils.validation import parse_date, parse_non_negative_money

salary_bp = Blueprint('salary', __name__)

def serialize(s):
    return {'id':s.id,'employee_id':s.employee_id,'basic_salary':float(s.basic_salary),'housing_allowance':float(s.housing_allowance),'transport_allowance':float(s.transport_allowance),'other_allowance':float(s.other_allowance),'effective_from':s.effective_from.isoformat(),'effective_to':s.effective_to.isoformat() if s.effective_to else None}

@salary_bp.get('/hr/salaries')
@login_required
def salaries(user):
    if user.role != 'HR': return jsonify({'error':'Forbidden'}),403
    employees=Employee.query.order_by(Employee.employee_code).all()
    return jsonify({'employees':[{'id':e.id,'employee_code':e.employee_code,'full_name':e.full_name,'department':e.department,'designation':e.designation,'salary_structures':[serialize(s) for s in sorted(e.salary_structures,key=lambda x:x.effective_from,reverse=True)]} for e in employees]})

@salary_bp.post('/hr/employees/<int:employee_id>/salary')
@login_required
def create_salary(user,employee_id):
    if user.role!='HR': return jsonify({'error':'Forbidden'}),403
    e=Employee.query.get_or_404(employee_id); data=request.get_json(silent=True) or {}
    try:
        start=parse_date(data.get('effective_from'), 'Effective from')
        end=parse_date(data.get('effective_to'), 'Effective to') if data.get('effective_to') else None
        establishment=parse_date(current_app.config['COMPANY_ESTABLISHMENT_DATE'], 'Company establishment date')
        if start < establishment:
            raise ValueError(f'Effective date cannot be before the company establishment date ({establishment.isoformat()}).')
        if end and end < start: raise ValueError('Effective end date must be after the effective start date.')
        vals={k:parse_non_negative_money(data.get(k,0),k.replace('_',' ').title()) for k in ['basic_salary','housing_allowance','transport_allowance','other_allowance']}
        if vals['basic_salary'] <= 0: raise ValueError('Basic salary must be greater than zero.')
        overlap=SalaryStructure.query.filter_by(employee_id=e.id).filter(SalaryStructure.effective_from <= (end or start)).all()
        for old in overlap:
            if old.effective_to is None or old.effective_to >= start: raise ValueError('Salary structure dates overlap an existing structure.')
        s=SalaryStructure(employee_id=e.id,effective_from=start,effective_to=end,**vals)
        db.session.add(s);db.session.add(AuditLog(user_id=user.id,action='SALARY_CREATED',entity_type='SalaryStructure',entity_id=e.id));db.session.commit();return jsonify(serialize(s)),201
    except ValueError as ex: db.session.rollback();return jsonify({'error':str(ex)}),400

@salary_bp.put('/hr/employees/<int:employee_id>/salary/<int:salary_id>')
@login_required
def update_salary(user,employee_id,salary_id):
    if user.role!='HR': return jsonify({'error':'Forbidden'}),403
    s=SalaryStructure.query.filter_by(id=salary_id,employee_id=employee_id).first_or_404();data=request.get_json(silent=True) or {}
    try:
        for k in ['basic_salary','housing_allowance','transport_allowance','other_allowance']:
            if k in data: setattr(s,k,parse_non_negative_money(data[k],k.replace('_',' ').title()))
        if 'basic_salary' in data and s.basic_salary <= 0: raise ValueError('Basic salary must be greater than zero.')
        if 'effective_to' in data: s.effective_to=parse_date(data['effective_to'], 'Effective to') if data['effective_to'] else None
        if s.effective_to and s.effective_to < s.effective_from: raise ValueError('Effective end date must be after the effective start date.')
        establishment=parse_date(current_app.config['COMPANY_ESTABLISHMENT_DATE'], 'Company establishment date')
        if s.effective_from < establishment: raise ValueError(f'Effective date cannot be before the company establishment date ({establishment.isoformat()}).')
        db.session.add(AuditLog(user_id=user.id,action='SALARY_UPDATED',entity_type='SalaryStructure',entity_id=s.id));db.session.commit();return jsonify(serialize(s))
    except ValueError as ex: db.session.rollback();return jsonify({'error':str(ex)}),400
