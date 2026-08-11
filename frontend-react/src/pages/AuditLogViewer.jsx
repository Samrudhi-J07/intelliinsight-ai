import React, { useState, useEffect } from 'react';
import axios from 'axios';
import { Search, Filter, Download, Shield, AlertTriangle, CheckCircle, Clock, ChevronLeft, ChevronRight, FileJson } from 'lucide-react';

import Card from '../components/ui/Card';
import Button from '../components/ui/Button';

const API_URL = 'https://intelliinsight-api.onrender.com/api';

const AuditLogViewer = () => {
  const [logs, setLogs] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);
  const [page, setPage] = useState(0);
  const [limit] = useState(25);
  
  // Filters
  const [eventType, setEventType] = useState('');
  const [severity, setSeverity] = useState('');
  const [userEmail, setUserEmail] = useState('');

  const fetchLogs = async () => {
    setLoading(true);
    try {
      const params = { limit, offset: page * limit };
      if (eventType) params.event_type = eventType;
      if (severity) params.severity = severity;
      if (userEmail) params.user_email = userEmail;

      const response = await axios.get(`${API_URL}/audit/logs`, { params });
      setLogs(response.data.logs);
      setError(null);
    } catch (err) {
      console.error("Failed to fetch logs", err);
      setError("Failed to load audit logs. Please try again later.");
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchLogs();
  }, [page, eventType, severity, userEmail]);

  const getSeverityColor = (sev) => {
    switch (sev) {
      case 'critical': return 'var(--danger)';
      case 'warning': return 'var(--warning)';
      default: return 'var(--success)';
    }
  };

  const getSeverityIcon = (sev) => {
    switch (sev) {
      case 'critical': return <AlertTriangle size={16} color="var(--danger)" />;
      case 'warning': return <AlertTriangle size={16} color="var(--warning)" />;
      default: return <CheckCircle size={16} color="var(--success)" />;
    }
  };

  const handleExportCSV = () => {
    if (!logs || logs.length === 0) return;
    const headers = ["ID", "Timestamp", "Event Type", "Severity", "User", "Action", "IP Address", "Status"];
    const csvRows = [headers.join(",")];
    
    logs.forEach(log => {
      // Escape commas in action text
      const safeAction = `"${log.action.replace(/"/g, '""')}"`;
      csvRows.push([
        log.id, 
        log.timestamp, 
        log.event_type, 
        log.event_severity, 
        log.user_email || "System", 
        safeAction, 
        log.ip_address || "N/A", 
        log.status
      ].join(","));
    });
    
    const csvStr = "data:text/csv;charset=utf-8," + encodeURIComponent(csvRows.join("\n"));
    const downloadAnchorNode = document.createElement('a');
    downloadAnchorNode.setAttribute("href", csvStr);
    downloadAnchorNode.setAttribute("download", "audit_logs_export.csv");
    document.body.appendChild(downloadAnchorNode);
    downloadAnchorNode.click();
    downloadAnchorNode.remove();
  };

  return (
    <div style={{ padding: '1.5rem', display: 'flex', flexDirection: 'column', gap: '1.5rem', height: '100%' }}>
      <div className="animate-fade-in" style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
        <div>
          <h1 style={{ fontSize: '1.8rem', fontWeight: 600, color: 'var(--text-primary)', display: 'flex', alignItems: 'center', gap: '0.75rem' }}>
            <Shield size={28} color="var(--primary-blue-700)" />
            Enterprise Audit Logs
          </h1>
          <p style={{ color: 'var(--text-secondary)', marginTop: '0.25rem' }}>Immutable, cryptographically signed activity trails</p>
        </div>
        <Button variant="outline" icon={<Download size={16} />} onClick={handleExportCSV}>
          Export CSV
        </Button>
      </div>

      {/* Filters */}
      <Card variant="glass" hoverLift={false} className="animate-fade-in stagger-1" style={{ display: 'flex', gap: '1rem', padding: '1rem' }}>
        <div style={{ display: 'flex', alignItems: 'center', gap: '0.5rem', color: 'var(--text-secondary)', fontWeight: 500 }}>
          <Filter size={18} /> Filters
        </div>
        
        <select 
          className="glass-input" 
          value={eventType} 
          onChange={(e) => setEventType(e.target.value)}
          style={{ width: '180px' }}
        >
          <option value="">All Event Types</option>
          <option value="auth">Authentication</option>
          <option value="data_access">Data Access</option>
          <option value="data_modify">Data Modification</option>
          <option value="api_access">API Access</option>
          <option value="admin_action">Admin Action</option>
        </select>

        <select 
          className="glass-input" 
          value={severity} 
          onChange={(e) => setSeverity(e.target.value)}
          style={{ width: '150px' }}
        >
          <option value="">All Severities</option>
          <option value="info">Info</option>
          <option value="warning">Warning</option>
          <option value="critical">Critical</option>
        </select>

        <div style={{ position: 'relative', flex: 1, maxWidth: '300px' }}>
          <Search size={16} color="var(--text-secondary)" style={{ position: 'absolute', left: '12px', top: '50%', transform: 'translateY(-50%)' }} />
          <input 
            type="text" 
            className="glass-input" 
            placeholder="Search by User Email..." 
            value={userEmail}
            onChange={(e) => setUserEmail(e.target.value)}
            style={{ paddingLeft: '2.5rem', width: '100%' }}
          />
        </div>
      </Card>

      {/* Table Area */}
      <Card variant="glass" hoverLift={false} className="animate-fade-in stagger-2" style={{ flex: 1, overflow: 'hidden', display: 'flex', flexDirection: 'column', padding: '0' }}>
        {error ? (
          <div style={{ padding: '2rem', textAlign: 'center', color: 'var(--danger)' }}>{error}</div>
        ) : loading ? (
          <div className="skeleton-loader" style={{ flex: 1, width: '100%' }}></div>
        ) : logs.length === 0 ? (
          <div style={{ padding: '3rem', textAlign: 'center', color: 'var(--text-secondary)' }}>No logs found matching filters.</div>
        ) : (
          <div style={{ overflowX: 'auto', flex: 1 }}>
            <table style={{ width: '100%', borderCollapse: 'collapse', textAlign: 'left' }}>
              <thead style={{ background: 'var(--glass-bg)', borderBottom: '1px solid var(--glass-border)' }}>
                <tr>
                  <th style={{ padding: '1.25rem 1rem', color: 'var(--text-secondary)', fontWeight: 600, fontSize: '0.85rem' }}>TIMESTAMP (UTC)</th>
                  <th style={{ padding: '1.25rem 1rem', color: 'var(--text-secondary)', fontWeight: 600, fontSize: '0.85rem' }}>EVENT</th>
                  <th style={{ padding: '1.25rem 1rem', color: 'var(--text-secondary)', fontWeight: 600, fontSize: '0.85rem' }}>USER</th>
                  <th style={{ padding: '1.25rem 1rem', color: 'var(--text-secondary)', fontWeight: 600, fontSize: '0.85rem' }}>ACTION DETAILS</th>
                  <th style={{ padding: '1.25rem 1rem', color: 'var(--text-secondary)', fontWeight: 600, fontSize: '0.85rem' }}>IP ADDRESS</th>
                  <th style={{ padding: '1.25rem 1rem', color: 'var(--text-secondary)', fontWeight: 600, fontSize: '0.85rem' }}>STATUS</th>
                </tr>
              </thead>
              <tbody>
                {logs.map((log) => (
                  <tr key={log.id} style={{ borderBottom: '1px solid var(--glass-border)', transition: 'background 0.2s' }} onMouseEnter={(e) => e.currentTarget.style.background = 'var(--glass-bg)'} onMouseLeave={(e) => e.currentTarget.style.background = 'transparent'}>
                    <td style={{ padding: '1rem', fontSize: '0.85rem', color: 'var(--text-secondary)', whiteSpace: 'nowrap' }}>
                      {new Date(log.timestamp).toLocaleString()}
                    </td>
                    <td style={{ padding: '1rem' }}>
                      <div style={{ display: 'inline-flex', alignItems: 'center', gap: '0.5rem', padding: '0.25rem 0.75rem', borderRadius: '12px', background: `${getSeverityColor(log.event_severity)}20`, border: `1px solid ${getSeverityColor(log.event_severity)}40` }}>
                        {getSeverityIcon(log.event_severity)}
                        <span style={{ fontSize: '0.8rem', fontWeight: 600, color: getSeverityColor(log.event_severity), textTransform: 'uppercase' }}>{log.event_type}</span>
                      </div>
                    </td>
                    <td style={{ padding: '1rem', fontSize: '0.9rem', color: 'var(--text-primary)' }}>
                      {log.user_email || 'System'}
                    </td>
                    <td style={{ padding: '1rem', fontSize: '0.9rem', color: 'var(--text-primary)' }}>
                      <div style={{ fontWeight: 500 }}>{log.action}</div>
                      {log.resource_name && <div style={{ fontSize: '0.8rem', color: 'var(--text-secondary)' }}>Resource: {log.resource_name}</div>}
                    </td>
                    <td style={{ padding: '1rem', fontSize: '0.85rem', color: 'var(--text-secondary)', fontFamily: 'monospace' }}>
                      {log.ip_address || 'N/A'}
                    </td>
                    <td style={{ padding: '1rem' }}>
                      <span style={{ display: 'inline-block', width: '8px', height: '8px', borderRadius: '50%', background: log.status === 'success' ? 'var(--success)' : 'var(--danger)', marginRight: '0.5rem' }}></span>
                      <span style={{ fontSize: '0.85rem', color: 'var(--text-secondary)', textTransform: 'capitalize' }}>{log.status}</span>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
        
        {/* Pagination */}
        <div style={{ padding: '1rem', borderTop: '1px solid var(--glass-border)', display: 'flex', justifyContent: 'space-between', alignItems: 'center', background: 'rgba(0,0,0,0.1)' }}>
          <div style={{ color: 'var(--text-secondary)', fontSize: '0.85rem' }}>
            Showing page {page + 1}
          </div>
          <div style={{ display: 'flex', gap: '0.5rem' }}>
            <Button 
              variant="glass"
              size="sm"
              onClick={() => setPage(p => Math.max(0, p - 1))}
              disabled={page === 0}
              icon={<ChevronLeft size={16} />}
            />
            <Button 
              variant="glass"
              size="sm"
              onClick={() => setPage(p => p + 1)}
              disabled={logs.length < limit}
              icon={<ChevronRight size={16} />}
            />
          </div>
        </div>
      </Card>
    </div>
  );
};

export default AuditLogViewer;
