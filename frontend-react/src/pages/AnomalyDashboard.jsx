import React, { useState, useEffect } from 'react';
import Plot from 'react-plotly.js';
import DatasetSelector from '../components/DatasetSelector';

export default function AnomalyDashboard() {
  const [data, setData] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);
  const [selectedDataset, setSelectedDataset] = useState('');

  useEffect(() => {
    if (!selectedDataset) return;
    
    setLoading(true);
    fetch(`https://intelliinsight-api.onrender.com/api/anomalies/detect?dataset=${encodeURIComponent(selectedDataset)}`)
      .then(res => {
        if (!res.ok) throw new Error('Failed to fetch anomalies');
        return res.json();
      })
      .then(resData => {
        setData(resData);
        setLoading(false);
        setError(null);
      })
      .catch(err => {
        setError(err.message);
        setLoading(false);
      });
  }, [selectedDataset]);

  if (loading) return (
    <div className="p-8">
      <div className="flex justify-between items-center mb-6">
        <h1 className="text-3xl font-bold">Real-Time Risk Monitoring</h1>
      </div>
      <div className="text-white">Scanning Data Stream for Anomalies...</div>
    </div>
  );
  
  if (error) return (
    <div className="p-8">
      <DatasetSelector selectedDataset={selectedDataset} setSelectedDataset={setSelectedDataset} />
      <div className="text-red-500 glass-panel">Error: {error}</div>
    </div>
  );
  if (!data) return (
    <div className="p-8">
      <DatasetSelector selectedDataset={selectedDataset} setSelectedDataset={setSelectedDataset} />
    </div>
  );

  const plotData = JSON.parse(data.plotly_json);

  return (
    <div className="p-8">
      <div className="flex justify-between items-center mb-6">
        <h1 className="text-3xl font-bold">Real-Time Risk Monitoring</h1>
        <DatasetSelector selectedDataset={selectedDataset} setSelectedDataset={setSelectedDataset} />
      </div>
      
      <div className="grid grid-cols-1 md:grid-cols-4 gap-4 mb-6">
        {Object.entries(data.report.severity_breakdown).map(([severity, count]) => (
          <div key={severity} className={`p-4 rounded-lg shadow-lg border-l-4 ${
            severity === 'Critical' ? 'bg-red-900/30 border-red-500 text-red-200' :
            severity === 'High' ? 'bg-orange-900/30 border-orange-500 text-orange-200' :
            severity === 'Medium' ? 'bg-yellow-900/30 border-yellow-500 text-yellow-200' :
            'bg-blue-900/30 border-blue-500 text-blue-200'
          }`}>
            <h3 className="text-lg font-bold">{severity} Anomalies</h3>
            <p className="text-3xl">{count}</p>
          </div>
        ))}
      </div>

      <div className="bg-white p-4 rounded-lg shadow-lg mb-8">
        <Plot
          data={plotData.data}
          layout={{...plotData.layout, width: undefined, height: 500, autosize: true}}
          useResizeHandler={true}
          style={{width: '100%', height: '100%'}}
        />
      </div>

      <h2 className="text-2xl font-bold mb-4">Active Alerts</h2>
      <div className="space-y-4">
        {data.alerts.map((alert, idx) => (
          <div key={idx} className={`p-6 rounded-lg shadow border-l-4 ${
            alert.severity === 'Critical' ? 'bg-red-900/20 border-red-500' :
            alert.severity === 'High' ? 'bg-orange-900/20 border-orange-500' :
            'bg-gray-800 border-gray-600'
          }`}>
            <div className="flex justify-between items-start mb-2">
              <h3 className="text-xl font-bold">{alert.title}</h3>
              <span className="text-sm text-gray-400">{new Date(alert.created_at).toLocaleString()}</span>
            </div>
            <p className="mb-4">{alert.message}</p>
            <div className="text-sm">
              <strong>Recommended Action:</strong> {alert.recommended_actions[0]}
            </div>
          </div>
        ))}
      </div>
    </div>
  );
}
