import {Bell, ArrowLeft} from 'lucide-react';
import {useNavigate} from 'react-router-dom';
import Sidebar from './Sidebar';
import {useAuth} from '../context/AuthContext';

export default function Layout({children,current,onNavigate}){
  const {user}=useAuth();
  const nav=useNavigate();
  const roleHome=user?.role==='HR'?'/hr/dashboard':user?.role==='MANAGER'?'/manager/dashboard':'/employee/dashboard';
  const isHome=current===roleHome;

  const handleBack=()=>{
    if(window.history.length>1){
      nav(-1);
      return;
    }
    if(!isHome){
      nav(roleHome,{replace:true});
    }
  };

  const topTitle=current?.includes('payroll')?'Payroll':current?.includes('dashboard')?'Dashboard':'HRIS Workspace';

  return <div className="layout">
    <Sidebar role={user.role} current={current} onNavigate={onNavigate}/>
    <main className="main">
      <header className="topbar">
        <div className="topbar-left">
          <button className="back-button" onClick={handleBack} title={isHome?'Go back in browser history':'Go back to the previous page'}>
            <ArrowLeft size={16}/><span>Back</span>
          </button>
          <div className="top-title">{topTitle}</div>
        </div>
        <div className="top-right">
          <Bell size={19} color="#667085"/>
          <span className="avatar">{user.employee?.full_name?.[0]||'U'}</span>
          <div><b style={{fontSize:13}}>{user.employee?.full_name||user.email}</b><div style={{fontSize:11,color:'#667085'}}>{user.role}</div></div>
        </div>
      </header>
      {children}
    </main>
  </div>
}
