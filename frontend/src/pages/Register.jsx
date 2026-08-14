import {useState} from 'react';
import {useAuth} from '../context/AuthContext';
import {COMPANY_ESTABLISHMENT_DATE, nameOnly, validEmail, validName, validEmployeeCode} from '../utils/validation';

export default function Register(){
  const {login}=useAuth();
  const [f,setF]=useState({full_name:'',email:'',password:'',confirm_password:'',role:'EMPLOYEE',department:'Engineering',designation:'Employee',employee_code:'',joining_date:'2026-01-01'}),[error,setError]=useState(''),[busy,setBusy]=useState(false);
  const submit=async e=>{
    e.preventDefault(); setError('');
    const name=f.full_name.trim();
    if(!validName(name)) return setError('Full name can contain alphabetic characters and spaces only.');
    if(!validEmail(f.email)) return setError('Enter a valid email address.');
    if(f.employee_code && !validEmployeeCode(f.employee_code)) return setError('Employee code may contain only letters, numbers, underscores and hyphens.');
    if(!f.joining_date || f.joining_date<COMPANY_ESTABLISHMENT_DATE) return setError(`Joining date cannot be before ${COMPANY_ESTABLISHMENT_DATE}.`);
    if(f.password.length<8)return setError('Password must be at least 8 characters.');
    if(f.password!==f.confirm_password)return setError('Passwords do not match.');
    setBusy(true);
    try{const r=await fetch(`${import.meta.env.VITE_API_URL||'http://127.0.0.1:5000/api'}/auth/register`,{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({...f,full_name:name,email:f.email.trim().toLowerCase()})});const d=await r.json();if(!r.ok)throw new Error(d.error);localStorage.setItem('hris_token',d.token);window.location.href='/'}catch(e){setError(e.message||'Registration failed')}finally{setBusy(false)}
  };
  return <div className="login-page"><div className="login-card"><div className="login-brand"><span className="brand-mark">H</span>HRIS One</div><h1>Create account</h1><p>Prototype registration for the HRIS.</p>{error&&<div className="error">{error}</div>}<form className="login-form" onSubmit={submit}>
    <div className="field"><label>Full name</label><input required value={f.full_name} onChange={e=>setF({...f,full_name:nameOnly(e.target.value)})} placeholder="e.g. Rose Anderson"/></div>
    <div className="field"><label>Email</label><input required type="email" value={f.email} onChange={e=>setF({...f,email:e.target.value})}/></div>
    <div className="form-grid"><div className="field"><label>Role</label><select value={f.role} onChange={e=>setF({...f,role:e.target.value})}><option value="EMPLOYEE">Employee</option><option value="MANAGER">Manager</option><option value="HR">HR (prototype)</option></select></div><div className="field"><label>Department</label><input value={f.department} onChange={e=>setF({...f,department:e.target.value})}/></div></div>
    <div className="field"><label>Designation</label><input value={f.designation} onChange={e=>setF({...f,designation:e.target.value})}/></div>
    <div className="form-grid"><div className="field"><label>Employee code (optional)</label><input value={f.employee_code} onChange={e=>setF({...f,employee_code:e.target.value})}/></div><div className="field"><label>Joining date</label><input type="date" min={COMPANY_ESTABLISHMENT_DATE} value={f.joining_date} onChange={e=>setF({...f,joining_date:e.target.value})}/></div></div>
    <div className="form-grid"><div className="field"><label>Password</label><input required type="password" value={f.password} onChange={e=>setF({...f,password:e.target.value})}/></div><div className="field"><label>Confirm password</label><input required type="password" value={f.confirm_password} onChange={e=>setF({...f,confirm_password:e.target.value})}/></div></div>
    <button className="btn btn-primary" disabled={busy}>{busy?'Creating…':'Create account'}</button>
  </form><div className="demo-box">Company establishment date: 01 Jan 2025. Joining dates cannot be earlier than this date.</div></div></div>
}
