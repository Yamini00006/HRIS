from datetime import date
from decimal import Decimal
from app import create_app
from app.extensions import db
from app.models import User, Employee, SalaryStructure, PayrollPeriod
from app.utils.auth import hash_password

app=create_app()
with app.app_context():
    db.drop_all(); db.create_all()
    users=[]
    demo=[('hr@example.com','HR','HR Admin','EMP0001','Human Resources','HR Manager'),('manager@example.com','MANAGER','Aarav Manager','EMP0002','Engineering','Engineering Manager'),('manager2@example.com','MANAGER','Diya Manager','EMP0003','Sales','Sales Manager')]
    for email,role,name,code,dept,desig in demo:
        u=User(email=email,password_hash=hash_password('Demo@123'),role=role); db.session.add(u); db.session.flush(); e=Employee(user_id=u.id,employee_code=code,full_name=name,department=dept,designation=desig,joining_date=date(2025,1,10)); db.session.add(e); users.append((u,e))
    db.session.flush()
    hr=users[0][1]; m1=users[1][1]; m2=users[2][1]
    employees=[]
    names=[('Yamini Rao','Engineering','Software Engineer',m1),('Rahul Das','Engineering','Frontend Engineer',m1),('Priya Nair','Engineering','QA Engineer',m1),('Arjun Shah','Engineering','Backend Engineer',m1),('Meera Iyer','Sales','Sales Executive',m2),('Kiran Paul','Sales','Account Executive',m2),('Ananya Sen','Finance','Financial Analyst',None),('Vikram Joshi','Operations','Operations Associate',None)]
    for i,(name,dept,desig,manager) in enumerate(names,4):
        u=User(email=f'employee{i}@example.com',password_hash=hash_password('Demo@123'),role='EMPLOYEE'); db.session.add(u); db.session.flush(); e=Employee(user_id=u.id,employee_code=f'EMP{i:04d}',full_name=name,department=dept,designation=desig,manager_id=manager.id if manager else None,joining_date=date(2025,1,10)); db.session.add(e); db.session.flush(); employees.append(e)
        base=Decimal(str(40000+i*1200)); db.session.add(SalaryStructure(employee_id=e.id,basic_salary=base,housing_allowance=5000,transport_allowance=2000,other_allowance=0,effective_from=date(2025,1,1)))
    db.session.flush()
    from app.models import SalaryStructure
    db.session.add(SalaryStructure(employee_id=m1.id,basic_salary=85000,housing_allowance=10000,transport_allowance=3000,other_allowance=0,effective_from=date(2025,1,1)))
    db.session.add(SalaryStructure(employee_id=m2.id,basic_salary=82000,housing_allowance=10000,transport_allowance=3000,other_allowance=0,effective_from=date(2025,1,1)))
    db.session.add(SalaryStructure(employee_id=hr.id,basic_salary=90000,housing_allowance=12000,transport_allowance=3000,other_allowance=0,effective_from=date(2025,1,1)))
    p=PayrollPeriod(period_name='July 2026',start_date=date(2026,7,1),end_date=date(2026,7,31),status='DRAFT'); db.session.add(p)
    db.session.commit()
    print('Seed complete. Demo password: Demo@123')
