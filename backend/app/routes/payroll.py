from datetime import datetime
import io
from flask import Blueprint, request, jsonify, send_file, current_app
from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas
from ..extensions import db
from ..models import Employee, SalaryStructure, PayrollPeriod, PayrollRecord, Payslip, AuditLog
from ..services.payroll import calculate_period, process_period
from ..utils.auth import login_required
from ..utils.validation import parse_date, validate_period_name

payroll_bp = Blueprint('payroll', __name__)

def money(v): return float(v or 0)

def record_json(r):
    return {'id':r.id,'employee_id':r.employee_id,'employee':r.employee.full_name,'employee_code':r.employee.employee_code,'department':r.employee.department,'gross':money(r.gross_salary),'deductions':money(r.total_deductions),'net':money(r.net_salary),'status':r.status,'error':r.error_message}

def period_json(p):
    records = p.records
    return {'id':p.id,'period_name':p.period_name,'start_date':p.start_date.isoformat(),'end_date':p.end_date.isoformat(),'status':p.status,'employees':len(records),'gross':money(sum(r.gross_salary or 0 for r in records)),'deductions':money(sum(r.total_deductions or 0 for r in records)),'net':money(sum(r.net_salary or 0 for r in records)),'errors':sum(r.status=='ERROR' for r in records),'records':[record_json(r) for r in records]}

def hr_only(user): return user.role == 'HR'

def manager_team(user):
    if user.role != 'MANAGER' or not user.employee:
        return []
    return Employee.query.filter_by(manager_id=user.employee.id).order_by(Employee.full_name.asc()).all()

def manager_period_json(period, team):
    records = {r.employee_id: r for r in period.records} if period else {}
    rows = []
    for employee in team:
        record = records.get(employee.id)
        if not record:
            status = 'NOT CALCULATED' if period and period.status == 'DRAFT' else 'PENDING'
            issue = 'Payroll has not been calculated for this period.' if period and period.status == 'DRAFT' else 'No payroll record available.'
        elif record.status == 'ERROR':
            status = 'ACTION NEEDED'; issue = 'Payroll information needs HR attention.'
        elif record.status == 'PROCESSED':
            status = 'PROCESSED'; issue = None
        else:
            status = record.status; issue = None
        rows.append({'employee_id':employee.id,'employee':employee.full_name,'employee_code':employee.employee_code,'department':employee.department,'status':status,'issue':issue})
    processed = sum(row['status'] == 'PROCESSED' for row in rows)
    attention = sum(row['status'] == 'ACTION NEEDED' for row in rows)
    return {'period':None if not period else {'id':period.id,'period_name':period.period_name,'start_date':period.start_date.isoformat(),'end_date':period.end_date.isoformat(),'status':period.status},'team':{'count':len(team),'processed':processed,'attention':attention},'records':rows}

@payroll_bp.get('/manager/payroll')
@login_required
def manager_payroll(user):
    if user.role != 'MANAGER': return jsonify({'error': 'Forbidden'}), 403
    team = manager_team(user); latest = PayrollPeriod.query.order_by(PayrollPeriod.start_date.desc()).first()
    return jsonify(manager_period_json(latest, team))

@payroll_bp.get('/hr/payroll')
@login_required
def list_payroll(user):
    if not hr_only(user): return jsonify({'error':'Forbidden'}), 403
    return jsonify({'periods':[period_json(p) for p in PayrollPeriod.query.order_by(PayrollPeriod.start_date.desc()).all()]})

@payroll_bp.post('/hr/payroll/periods')
@login_required
def create_period(user):
    if not hr_only(user): return jsonify({'error':'Forbidden'}), 403
    data = request.get_json(silent=True) or {}
    try:
        name = validate_period_name(data.get('period_name') or '')
        start = parse_date(data.get('start_date'), 'Start date')
        end = parse_date(data.get('end_date'), 'End date')
        establishment = parse_date(current_app.config['COMPANY_ESTABLISHMENT_DATE'], 'Company establishment date')
        if start < establishment:
            return jsonify({'error': f'Payroll cannot start before the company establishment date ({establishment.isoformat()}).'}), 400
        if end < establishment:
            return jsonify({'error': f'Payroll cannot end before the company establishment date ({establishment.isoformat()}).'}), 400
        if start >= end:
            return jsonify({'error':'End date must be after start date.'}), 400
    except ValueError as exc:
        return jsonify({'error':str(exc)}), 400
    overlap = PayrollPeriod.query.filter(PayrollPeriod.start_date <= end, PayrollPeriod.end_date >= start).first()
    if overlap: return jsonify({'error':'This payroll period overlaps an existing payroll period.'}), 409
    p = PayrollPeriod(period_name=name,start_date=start,end_date=end,status='DRAFT')
    db.session.add(p); db.session.add(AuditLog(user_id=user.id,action='PAYROLL_PERIOD_CREATED',entity_type='PayrollPeriod',details=name)); db.session.commit()
    return jsonify(period_json(p)), 201

@payroll_bp.get('/hr/payroll/periods/<int:period_id>')
@login_required
def get_period(user, period_id):
    if not hr_only(user): return jsonify({'error':'Forbidden'}), 403
    p = PayrollPeriod.query.get_or_404(period_id); return jsonify(period_json(p))

@payroll_bp.post('/hr/payroll/periods/<int:period_id>/calculate')
@login_required
def calculate(user, period_id):
    if not hr_only(user): return jsonify({'error':'Forbidden'}), 403
    p = PayrollPeriod.query.get_or_404(period_id)
    if p.status in ('PROCESSED','CLOSED'): return jsonify({'error':'Processed or closed payroll cannot be recalculated.'}), 409
    try:
        errors = calculate_period(p); db.session.add(AuditLog(user_id=user.id,action='PAYROLL_CALCULATED',entity_type='PayrollPeriod',entity_id=p.id,details=f'errors={len(errors)}')); db.session.commit()
        return jsonify({'period':period_json(p),'message':f'Payroll calculated with {len(errors)} error(s).'}), 200
    except Exception as e:
        db.session.rollback(); return jsonify({'error':str(e)}), 400

@payroll_bp.post('/hr/payroll/periods/<int:period_id>/process')
@login_required
def process(user, period_id):
    if not hr_only(user): return jsonify({'error':'Forbidden'}), 403
    p = PayrollPeriod.query.get_or_404(period_id)
    try:
        process_period(p); db.session.add(AuditLog(user_id=user.id,action='PAYROLL_PROCESSED',entity_type='PayrollPeriod',entity_id=p.id)); db.session.commit()
        return jsonify({'period':period_json(p),'message':'Payroll processed and payslips generated.'})
    except ValueError as e: db.session.rollback(); return jsonify({'error':str(e)}), 409

@payroll_bp.get('/hr/payroll/records/<int:record_id>')
@login_required
def hr_record(user, record_id):
    if not hr_only(user): return jsonify({'error':'Forbidden'}), 403
    r = PayrollRecord.query.get_or_404(record_id)
    return jsonify({'record':record_json(r),'earnings':[{'type':e.earning_type,'amount':money(e.amount)} for e in r.earnings],'deductions':[{'type':d.deduction_type,'amount':money(d.amount)} for d in r.deductions]})

@payroll_bp.get('/employee/payroll')
@login_required
def employee_payroll(user):
    if not user.employee: return jsonify({'error':'Employee profile not found'}),404
    records = PayrollRecord.query.filter_by(employee_id=user.employee.id).join(PayrollPeriod).order_by(PayrollPeriod.start_date.desc()).all()
    return jsonify({'records':[record_json(r) | {'period':r.period.period_name} for r in records]})

@payroll_bp.get('/employee/payroll/<int:record_id>')
@login_required
def employee_record(user, record_id):
    r = PayrollRecord.query.get_or_404(record_id)
    if not user.employee or r.employee_id != user.employee.id: return jsonify({'error':'You are not allowed to access this payroll record.'}),403
    return jsonify({'record':record_json(r),'period':r.period.period_name,'earnings':[{'type':e.earning_type,'amount':money(e.amount)} for e in r.earnings],'deductions':[{'type':d.deduction_type,'amount':money(d.amount)} for d in r.deductions],'payslip':None if not r.payslip else {'id':r.payslip.id,'number':r.payslip.payslip_number}})

@payroll_bp.get('/employee/payslips/<int:payslip_id>')
@login_required
def payslip_pdf(user, payslip_id):
    p = Payslip.query.get_or_404(payslip_id); r=p.record
    if not user.employee or r.employee_id != user.employee.id: return jsonify({'error':'You are not allowed to access this payslip.'}),403
    buf=io.BytesIO(); c=canvas.Canvas(buf,pagesize=A4); w,h=A4
    c.setTitle(p.payslip_number); c.setFont('Helvetica-Bold',20); c.drawString(50,h-60,'Acme HRIS — Payslip')
    c.setFont('Helvetica',10); c.drawString(50,h-82,f'Payslip: {p.payslip_number}'); c.drawString(50,h-98,f'Period: {r.period.period_name}')
    y=h-140; c.setFont('Helvetica-Bold',11); c.drawString(50,y,'Employee Information'); y-=22; c.setFont('Helvetica',10)
    for label,value in [('Name',r.employee.full_name),('Employee ID',r.employee.employee_code),('Department',r.employee.department),('Designation',r.employee.designation)]: c.drawString(50,y,f'{label}: {value}'); y-=18
    y-=10; c.setFont('Helvetica-Bold',11); c.drawString(50,y,'Earnings'); y-=20; c.setFont('Helvetica',10)
    for e in r.earnings: c.drawString(60,y,e.earning_type); c.drawRightString(540,y,f'₹{float(e.amount):,.2f}'); y-=18
    y-=10; c.setFont('Helvetica-Bold',11); c.drawString(50,y,'Deductions'); y-=20; c.setFont('Helvetica',10)
    for d in r.deductions: c.drawString(60,y,d.deduction_type); c.drawRightString(540,y,f'₹{float(d.amount):,.2f}'); y-=18
    y-=15; c.setFont('Helvetica-Bold',12); c.drawString(50,y,'Gross Salary'); c.drawRightString(540,y,f'₹{float(r.gross_salary):,.2f}'); y-=22; c.drawString(50,y,'Total Deductions'); c.drawRightString(540,y,f'₹{float(r.total_deductions):,.2f}'); y-=24; c.setFont('Helvetica-Bold',14); c.drawString(50,y,'Net Salary'); c.drawRightString(540,y,f'₹{float(r.net_salary):,.2f}')
    c.setFont('Helvetica-Oblique',8); c.drawString(50,35,'Prototype payslip. Deductions are illustrative and not statutory tax calculations.')
    c.save(); buf.seek(0); return send_file(buf, mimetype='application/pdf', as_attachment=True, download_name=f'{p.payslip_number}.pdf')
