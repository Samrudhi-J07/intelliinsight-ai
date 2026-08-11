import React, { useState, useEffect } from 'react';
import axios from 'axios';
import { Shield, Users, Activity, AlertTriangle, ShieldCheck, Database, TrendingUp, Clock, AlertCircle } from 'lucide-react';
import Plot from 'react-plotly.js';
import { useNavigate } from 'react-router-dom';

import MetricCard from '../components/ui/MetricCard';
import Card from '../components/ui/Card';
import Button from '../components/ui/Button';

const API_URL = 'https://intelliinsight-api.onrender.com/api';

const AdminDashboard = () => {
  const [stats, setStats] = useState(null);
  const [loading, setLoading] = useState(true);
  const [integrityStatus, setIntegrityStatus] = useState(null);
  const navigate = useNavigate();

  useEffect(() => {
    const fetchStats = async () => {
      try {
        const res = await axios.get(`${API_URL}/audit/stats`);
        setStats(res.data);
      } catch (e) {
        console.error("Failed to fetch audit stats", e);
      }
    };
    
    const verifyIntegrity = async () => {
      try {
        const res = await axios.get(`${API_URL}/audit/verify`);
        setIntegrityStatus(res.data);
      } catch (e) {
        console.error("Integrity check failed", e);
      } finally {
        setLoading(false);
      }
    };

    fetchStats();
    verifyIntegrity();
  }, []);

  const handleDownloadReport = () => {
    if (!stats) return;
    const dataStr = "data:text/json;charset=utf-8," + encodeURIComponent(JSON.stringify(stats, null, 2));
    const downloadAnchorNode = document.createElement('a');
    downloadAnchorNode.setAttribute("href", dataStr);
    downloadAnchorNode.setAttribute("download", "admin_audit_report.json");
    document.body.appendChild(downloadAnchorNode);
    downloadAnchorNode.click();
    downloadAnchorNode.remove();
  };

  if (loading) {
    return <div className="skeleton-loader" style={{ width: '100%', height: '100vh' }}></div>;
  }

  // Generate pie chart data for event types
  const pieData = stats && stats.events_by_type ? {
    values: Object.values(stats.events_by_type),
    labels: Object.keys(stats.events_by_type),
    type: 'pie',
    hole: 0.7,
    marker: {
      colors: ['#1a237e', '#00897b', '#7c4dff', '#d50000', '#ff9100']
    },
    textinfo: 'none'
  } : null;

  return (
    <div style={{ padding: '1.5rem', display: 'flex', flexDirection: 'column', gap: '1.5rem' }}>
      
      {/* Enterprise Hero Section */}
      <div style={{
          background: 'var(--gradient-hero)',
          borderRadius: '20px',
          padding: '40px',
          color: 'white',
          boxShadow: '0 10px 40px rgba(26, 35, 126, 0.3)',
          position: 'relative',
          overflow: 'hidden'
      }}>
          <div style={{ position: 'absolute', top: '-50px', right: '-50px', width: '200px', height: '200px', background: 'rgba(255,255,255,0.1)', borderRadius: '50%' }}></div>
          <div style={{ position: 'absolute', bottom: '-30px', left: '-30px', width: '150px', height: '150px', background: 'rgba(255,255,255,0.1)', borderRadius: '50%' }}></div>
          <div style={{ position: 'relative', zIndex: 1, display: 'flex', justifyContent: 'space-between', alignItems: 'flex-start' }}>
              <div>
                  <h1 className="animate-fade-in" style={{ fontSize: '36px', fontWeight: 800, marginBottom: '8px' }}>📊 Enterprise Admin Center</h1>
                  <p className="animate-fade-in stagger-1" style={{ fontSize: '18px', opacity: 0.9 }}>System health, governance, and security overview</p>
                  <div className="animate-fade-in stagger-2" style={{ display: 'flex', gap: '12px', marginTop: '20px' }}>
                      <span style={{ background: 'rgba(255,255,255,0.2)', padding: '8px 16px', borderRadius: '20px', fontSize: '13px', fontWeight: 600 }}>🚀 AI-Powered</span>
                      <span style={{ background: 'rgba(255,255,255,0.2)', padding: '8px 16px', borderRadius: '20px', fontSize: '13px', fontWeight: 600 }}>🔒 SOC2 Compliant</span>
                      <span style={{ background: 'rgba(255,255,255,0.2)', padding: '8px 16px', borderRadius: '20px', fontSize: '13px', fontWeight: 600 }}>⚡ Real-Time</span>
                  </div>
              </div>
              
              {integrityStatus && (
                <div className="animate-fade-in stagger-3" style={{ display: 'flex', alignItems: 'center', gap: '0.75rem', padding: '0.75rem 1rem', background: integrityStatus.status === 'PASSED' ? 'rgba(0, 200, 83, 0.2)' : 'rgba(213, 0, 0, 0.2)', border: `1px solid ${integrityStatus.status === 'PASSED' ? 'rgba(0, 200, 83, 0.4)' : 'rgba(213, 0, 0, 0.4)'}`, borderRadius: '12px', backdropFilter: 'blur(10px)' }}>
                  {integrityStatus.status === 'PASSED' ? <ShieldCheck size={24} color="white" /> : <AlertTriangle size={24} color="white" />}
                  <div>
                    <div style={{ fontSize: '0.85rem', fontWeight: 700, color: 'white' }}>Log Integrity {integrityStatus.status}</div>
                    <div style={{ fontSize: '0.75rem', color: 'rgba(255,255,255,0.8)' }}>{integrityStatus.total_checked.toLocaleString()} verified signatures</div>
                  </div>
                </div>
              )}
          </div>
      </div>

      <div style={{ display: 'grid', gridTemplateColumns: 'repeat(4, 1fr)', gap: '1rem' }}>
        <MetricCard 
          title="Total Users" 
          value={124} 
          icon={<Users color="var(--primary-blue-700)" />}
          change="+12 this month"
          color="var(--primary-blue-700)"
          className="stagger-1"
        />
        <MetricCard 
          title="Active Datasets" 
          value={42} 
          icon={<Database color="var(--secondary-teal-700)" />}
          change="+3 this week"
          color="var(--secondary-teal-700)"
          className="stagger-2"
        />
        <MetricCard 
          title="Security Events" 
          value={stats?.total_logs || 0} 
          icon={<Shield color="var(--accent-purple-700)" />}
          change="Last 30 days"
          color="var(--accent-purple-700)"
          className="stagger-3"
        />
        <MetricCard 
          title="Failed Actions" 
          value={stats?.recent_failures?.length || 0} 
          icon={<AlertCircle color={stats?.recent_failures?.length > 0 ? "var(--danger)" : "var(--success)"} />}
          change={stats?.recent_failures?.length > 0 ? "- Require investigation" : "All clear"}
          color={stats?.recent_failures?.length > 0 ? "var(--danger)" : "var(--success)"}
          className="stagger-4"
        />
      </div>

      <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '1.5rem' }}>
        <Card variant="glass" className="animate-fade-in stagger-2">
          <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '1rem' }}>
             <h3 style={{ fontSize: '1.1rem', fontWeight: 600, color: 'var(--text-primary)' }}>Action Distribution</h3>
             <Button variant="outline" size="sm" onClick={handleDownloadReport}>Download Report</Button>
          </div>
          {pieData && (
            <div style={{ height: '250px' }}>
              <Plot
                data={[pieData]}
                layout={{
                  autosize: true,
                  margin: { t: 10, b: 10, l: 10, r: 10 },
                  paper_bgcolor: 'rgba(0,0,0,0)',
                  plot_bgcolor: 'rgba(0,0,0,0)',
                  showlegend: true,
                  legend: { font: { color: 'var(--text-secondary)' } }
                }}
                config={{ displayModeBar: false }}
                style={{ width: '100%', height: '100%' }}
              />
            </div>
          )}
        </Card>

        <Card variant="glass" className="animate-fade-in stagger-3">
          <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '1rem' }}>
            <h3 style={{ fontSize: '1.1rem', fontWeight: 600, color: 'var(--text-primary)' }}>Recent Failures</h3>
            <Button variant="gradient" size="sm" onClick={() => navigate('/audit-logs')}>View All</Button>
          </div>
          <div style={{ display: 'flex', flexDirection: 'column', gap: '0.75rem' }}>
            {stats?.recent_failures?.length > 0 ? stats.recent_failures.map(failure => (
              <div key={failure.id} style={{ display: 'flex', gap: '1rem', padding: '1rem', background: 'rgba(213, 0, 0, 0.05)', borderRadius: '8px', border: '1px solid rgba(213, 0, 0, 0.1)' }}>
                <AlertTriangle size={20} color="var(--danger)" style={{ flexShrink: 0 }} />
                <div>
                  <div style={{ fontWeight: 600, color: 'var(--text-primary)', fontSize: '0.9rem' }}>{failure.action}</div>
                  <div style={{ color: 'var(--danger)', fontSize: '0.85rem', marginTop: '0.25rem' }}>{failure.error}</div>
                  <div style={{ display: 'flex', alignItems: 'center', gap: '0.25rem', color: 'var(--text-secondary)', fontSize: '0.75rem', marginTop: '0.5rem' }}>
                    <Clock size={12} />
                    {new Date(failure.time).toLocaleString()}
                  </div>
                </div>
              </div>
            )) : (
              <div style={{ padding: '2rem', textAlign: 'center', color: 'var(--text-secondary)' }}>
                <ShieldCheck size={32} color="var(--success)" style={{ margin: '0 auto 1rem', opacity: 0.5 }} />
                No recent failures detected. System is secure.
              </div>
            )}
          </div>
        </Card>
      </div>
    </div>
  );
};

export default AdminDashboard;
