import {useEffect, useState} from 'react';
import {AlertCircle, CheckCircle2, Clock3, Users, Mail} from 'lucide-react';
import api from '../services/api';

export default function ManagerPayroll() {
  const [data, setData] = useState(null);
  const [error, setError] = useState('');

  useEffect(() => {
    api.get('/manager/payroll')
      .then(r => setData(r.data))
      .catch(e => setError(e.response?.data?.error || 'Unable to load team payroll status.'));
  }, []);

  if (error) {
    return <div className="content"><div className="error">{error}</div></div>;
  }

  if (!data) {
    return <div className="content"><div className="card">Loading team payroll…</div></div>;
  }

  const period = data.period;
  const team = data.team;
  const status = period?.status || 'NOT STARTED';
  const isProcessed = status === 'PROCESSED';
  const hasAttention = team.attention > 0;

  return (
    <div className="content">
      <div className="eyebrow">Manager · Payroll</div>
      <h1 className="h1">Team payroll</h1>
      <p className="sub">
        Stay informed about your team's payroll status without exposing confidential compensation details.
      </p>

      <div className="grid grid-4">
        <div className="card">
          <div className="metric-label">Current pay period</div>
          <div className="metric-value" style={{fontSize: 20}}>{period?.period_name || 'Not started'}</div>
          <div className="metric-meta">{period ? `${period.start_date} to ${period.end_date}` : 'Awaiting HR payroll setup'}</div>
        </div>
        <div className="card">
          <div style={{display:'flex',justifyContent:'space-between'}}>
            <span className="metric-label">Payroll status</span>
            {isProcessed ? <CheckCircle2 size={18} color="#16794c"/> : <Clock3 size={18} color="#a45b00"/>}
          </div>
          <div className="metric-value" style={{fontSize: 20}}>{status}</div>
          <div className="metric-meta">Managed by HR</div>
        </div>
        <div className="card">
          <div style={{display:'flex',justifyContent:'space-between'}}>
            <span className="metric-label">Team members</span>
            <Users size={18} color="#5970d5"/>
          </div>
          <div className="metric-value">{team.count}</div>
          <div className="metric-meta">Employees reporting to you</div>
        </div>
        <div className="card">
          <div style={{display:'flex',justifyContent:'space-between'}}>
            <span className="metric-label">Needs attention</span>
            {hasAttention ? <AlertCircle size={18} color="#b42318"/> : <CheckCircle2 size={18} color="#16794c"/>}
          </div>
          <div className="metric-value">{team.attention}</div>
          <div className="metric-meta">Payroll records requiring HR attention</div>
        </div>
      </div>

      <div className="section grid grid-2">
        <div className="card">
          <div className="card-title">Payroll progress</div>
          <div className="progress-row">
            <span>Team payroll records</span>
            <b>{team.processed} / {team.count} processed</b>
          </div>
          <div className="progress-track">
            <div className="progress-fill" style={{width: `${team.count ? (team.processed / team.count) * 100 : 0}%`}} />
          </div>
          <p className="sub" style={{marginTop:12, marginBottom:0}}>
            {isProcessed
              ? "Your team's payroll has been processed for the current period."
              : "HR is responsible for calculating, reviewing and processing payroll."}
          </p>
        </div>
        <div className="card">
          <div className="card-title">Manager access</div>
          <p className="sub" style={{marginBottom:14}}>
            Payroll amounts, deductions and salary structures are confidential. This view gives you operational status only.
          </p>
          <button className="btn btn-secondary" onClick={() => window.location.href = 'mailto:hr@example.com'}>
            <Mail size={15} style={{verticalAlign:'-2px', marginRight:7}}/> Contact HR
          </button>
        </div>
      </div>

      <div className="section card">
        <div style={{display:'flex',justifyContent:'space-between',alignItems:'center',marginBottom:16}}>
          <div>
            <div className="card-title" style={{marginBottom:5}}>Team payroll status</div>
            <div className="metric-meta">Individual salary amounts are intentionally hidden.</div>
          </div>
          <span className={`badge ${isProcessed ? 'badge-green' : hasAttention ? 'badge-red' : 'badge-orange'}`}>
            {isProcessed ? 'All processed' : hasAttention ? 'Attention needed' : 'In progress'}
          </span>
        </div>

        {!team.count ? (
          <div className="empty">No employees are currently assigned to your team.</div>
        ) : (
          <div className="table-wrap">
            <table className="table">
              <thead>
                <tr>
                  <th>Employee</th>
                  <th>Department</th>
                  <th>Payroll status</th>
                  <th>Notes</th>
                </tr>
              </thead>
              <tbody>
                {data.records.map(row => (
                  <tr key={row.employee_id}>
                    <td>
                      <b>{row.employee}</b><br/>
                      <span style={{fontSize:11,color:'#667085'}}>{row.employee_code}</span>
                    </td>
                    <td>{row.department}</td>
                    <td>
                      <span className={`badge ${row.status === 'PROCESSED' ? 'badge-green' : row.status === 'ACTION NEEDED' ? 'badge-red' : 'badge-orange'}`}>
                        {row.status}
                      </span>
                    </td>
                    <td>{row.issue || 'No action required.'}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </div>
    </div>
  );
}
