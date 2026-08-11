import React, { useState, useEffect } from 'react';
import { ShieldCheck, ShieldAlert, CheckCircle, AlertTriangle, EyeOff, Hash, Trash2 } from 'lucide-react';
import DatasetSelector from '../components/DatasetSelector';

export default function ComplianceDashboard() {
  const [selectedDataset, setSelectedDataset] = useState('');
  const [report, setReport] = useState(null);
  const [loading, setLoading] = useState(false);
  const [actionLoading, setActionLoading] = useState(false);
  const [error, setError] = useState('');
  const [successMsg, setSuccessMsg] = useState('');
  const [selectedColumns, setSelectedColumns] = useState([]);
  
  useEffect(() => {
    if (!selectedDataset) {
      setReport(null);
      return;
    }
    scanDataset();
  }, [selectedDataset]);

  const scanDataset = async () => {
    setLoading(true);
    setError('');
    setSuccessMsg('');
    try {
      const res = await fetch(`https://intelliinsight-api.onrender.com/api/compliance/scan?dataset=${encodeURIComponent(selectedDataset)}`);
      const data = await res.json();
      if (!res.ok) throw new Error(data.detail || 'Scan failed');
      setReport(data);
      // pre-select all flagged columns
      setSelectedColumns(data.flagged_columns.map(c => c.column));
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  };

  const handleAnonymize = async (strategy) => {
    if (selectedColumns.length === 0) {
      setError('Select at least one column to anonymize.');
      return;
    }
    
    setActionLoading(true);
    setError('');
    setSuccessMsg('');
    
    try {
      const res = await fetch('https://intelliinsight-api.onrender.com/api/compliance/anonymize', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          dataset: selectedDataset,
          columns: selectedColumns,
          strategy: strategy
        })
      });
      const data = await res.json();
      if (!res.ok) throw new Error(data.detail || 'Anonymization failed');
      setSuccessMsg(data.message);
      // Re-scan to verify changes
      await scanDataset();
    } catch (err) {
      setError(err.message);
    } finally {
      setActionLoading(false);
    }
  };

  const toggleColumn = (colName) => {
    setSelectedColumns(prev => 
      prev.includes(colName) ? prev.filter(c => c !== colName) : [...prev, colName]
    );
  };

  return (
    <div className="p-8">
      <div className="flex justify-between items-center mb-6">
        <h1 className="text-3xl font-bold flex items-center gap-3">
          <ShieldCheck size={32} className="text-blue-400" />
          Data Compliance & Anonymization
        </h1>
        <DatasetSelector selectedDataset={selectedDataset} setSelectedDataset={setSelectedDataset} />
      </div>
      
      <p className="text-gray-400 mb-8 max-w-4xl">
        Scan your datasets for Personally Identifiable Information (PII) and Protected Health Information (PHI) to ensure GDPR and HIPAA readiness. Apply masking or hashing instantly.
      </p>

      {error && <div className="bg-red-900/50 border border-red-500 text-red-200 p-4 rounded mb-6 flex items-center gap-2"><AlertTriangle size={18}/> {error}</div>}
      {successMsg && <div className="bg-green-900/50 border border-green-500 text-green-200 p-4 rounded mb-6 flex items-center gap-2"><CheckCircle size={18}/> {successMsg}</div>}

      {!selectedDataset && (
        <div className="bg-gray-800/50 border border-gray-700 border-dashed rounded-xl p-12 text-center text-gray-500">
          Select a dataset above to scan for compliance risks.
        </div>
      )}

      {loading && !report && (
        <div className="text-white p-8 text-center animate-pulse">Scanning dataset for PII/PHI...</div>
      )}

      {report && (
        <div className="grid grid-cols-1 lg:grid-cols-3 gap-8">
          
          {/* Compliance Score */}
          <div className="bg-gray-800 border border-gray-700 p-6 rounded-xl shadow-xl flex flex-col items-center justify-center col-span-1 h-fit">
            <h2 className="text-xl font-bold mb-4 text-gray-300">Compliance Score</h2>
            
            <div className="relative w-40 h-40 flex items-center justify-center">
              <svg viewBox="0 0 36 36" className="w-full h-full transform -rotate-90">
                <path
                  d="M18 2.0845
                    a 15.9155 15.9155 0 0 1 0 31.831
                    a 15.9155 15.9155 0 0 1 0 -31.831"
                  fill="none"
                  stroke="rgba(255,255,255,0.1)"
                  strokeWidth="3"
                />
                <path
                  d="M18 2.0845
                    a 15.9155 15.9155 0 0 1 0 31.831
                    a 15.9155 15.9155 0 0 1 0 -31.831"
                  fill="none"
                  stroke={report.compliance_score > 80 ? '#4ade80' : report.compliance_score > 50 ? '#facc15' : '#f87171'}
                  strokeWidth="3"
                  strokeDasharray={`${report.compliance_score}, 100`}
                  className="transition-all duration-1000 ease-out"
                />
              </svg>
              <div className="absolute inset-0 flex flex-col items-center justify-center">
                <span className="text-4xl font-bold">{report.compliance_score}</span>
                <span className="text-xs text-gray-400">/ 100</span>
              </div>
            </div>
            
            <p className="mt-6 text-center text-sm text-gray-400">
              {report.compliance_score === 100 ? 'No PII detected. Dataset is compliant.' : 'Sensitive information detected. Action recommended.'}
            </p>
          </div>

          {/* Action Center & Detected Columns */}
          <div className="col-span-2 flex flex-col gap-6">
            <div className="bg-gray-800 border border-gray-700 p-6 rounded-xl shadow-xl">
              <div className="flex justify-between items-center mb-6">
                <h2 className="text-xl font-bold flex items-center gap-2">
                  <ShieldAlert className="text-yellow-400" />
                  Flagged Columns ({report.flagged_columns.length})
                </h2>
                
                {report.flagged_columns.length > 0 && (
                  <div className="flex gap-2">
                    <button 
                      onClick={() => handleAnonymize('mask')}
                      disabled={actionLoading}
                      className="bg-blue-600 hover:bg-blue-700 text-white px-3 py-1.5 rounded text-sm font-semibold flex items-center gap-1 transition-colors"
                      title="Mask everything except last 4 characters"
                    >
                      <EyeOff size={16} /> Mask
                    </button>
                    <button 
                      onClick={() => handleAnonymize('hash')}
                      disabled={actionLoading}
                      className="bg-purple-600 hover:bg-purple-700 text-white px-3 py-1.5 rounded text-sm font-semibold flex items-center gap-1 transition-colors"
                      title="SHA-256 Hash the entire column"
                    >
                      <Hash size={16} /> Hash
                    </button>
                    <button 
                      onClick={() => handleAnonymize('drop')}
                      disabled={actionLoading}
                      className="bg-red-600 hover:bg-red-700 text-white px-3 py-1.5 rounded text-sm font-semibold flex items-center gap-1 transition-colors"
                      title="Permanently delete the column"
                    >
                      <Trash2 size={16} /> Drop
                    </button>
                  </div>
                )}
              </div>

              {report.flagged_columns.length === 0 ? (
                <div className="text-gray-400 text-center py-8">
                  <CheckCircle size={48} className="mx-auto mb-3 text-green-500 opacity-50" />
                  No sensitive columns detected.
                </div>
              ) : (
                <div className="overflow-x-auto">
                  <table className="w-full text-left border-collapse">
                    <thead>
                      <tr className="border-b border-gray-700 text-gray-400 text-sm">
                        <th className="py-3 px-4 font-medium"><input type="checkbox" checked={selectedColumns.length === report.flagged_columns.length} onChange={(e) => setSelectedColumns(e.target.checked ? report.flagged_columns.map(c => c.column) : [])} /></th>
                        <th className="py-3 px-4 font-medium">Column Name</th>
                        <th className="py-3 px-4 font-medium">Detected Entities</th>
                        <th className="py-3 px-4 font-medium">Risk Level</th>
                      </tr>
                    </thead>
                    <tbody>
                      {report.flagged_columns.map((col, idx) => (
                        <tr key={idx} className="border-b border-gray-700/50 hover:bg-gray-700/30">
                          <td className="py-3 px-4">
                            <input 
                              type="checkbox" 
                              checked={selectedColumns.includes(col.column)} 
                              onChange={() => toggleColumn(col.column)} 
                            />
                          </td>
                          <td className="py-3 px-4 font-semibold text-white">{col.column}</td>
                          <td className="py-3 px-4 text-sm text-gray-300">
                            {col.types.map(t => (
                              <span key={t} className="inline-block bg-gray-700 rounded px-2 py-1 mr-2">{t}</span>
                            ))}
                          </td>
                          <td className="py-3 px-4">
                            <span className={`text-xs font-bold px-2 py-1 rounded ${
                              col.risk_level === 'Critical' ? 'bg-red-900/50 text-red-400 border border-red-500' :
                              col.risk_level === 'High' ? 'bg-orange-900/50 text-orange-400 border border-orange-500' :
                              'bg-yellow-900/50 text-yellow-400 border border-yellow-500'
                            }`}>
                              {col.risk_level}
                            </span>
                          </td>
                        </tr>
                      ))}
                    </tbody>
                  </table>
                </div>
              )}
            </div>
          </div>
        </div>
      )}
    </div>
  );
}
