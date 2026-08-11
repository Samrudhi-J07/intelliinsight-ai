import React, { useState, useEffect } from 'react';
import Plot from 'react-plotly.js';
import DatasetSelector from '../components/DatasetSelector';

export default function HealthScoreDashboard() {
  const [data, setData] = useState(null);
  const [error, setError] = useState(null);
  const [loading, setLoading] = useState(false);
  const [selectedDataset, setSelectedDataset] = useState('');

  useEffect(() => {
    if (!selectedDataset) return;
    
    setLoading(true);
    fetch(`https://intelliinsight-api.onrender.com/api/health/score?dataset=${encodeURIComponent(selectedDataset)}`)
      .then(res => {
        if (!res.ok) throw new Error('Failed to fetch health score');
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

  if (loading) return <div className="p-8 text-white">Calculating Business Health Score...</div>;
  if (error) return (
    <div className="p-8">
      <DatasetSelector selectedDataset={selectedDataset} setSelectedDataset={setSelectedDataset} />
      <div className="text-red-400 text-lg font-semibold">Error: {error}. Please try uploading a valid dataset or checking the server.</div>
    </div>
  );
  if (!data) return (
    <div className="p-8">
      <DatasetSelector selectedDataset={selectedDataset} setSelectedDataset={setSelectedDataset} />
      <div className="text-white">Waiting for dataset selection...</div>
    </div>
  );

  const radarData = JSON.parse(data.radar_plotly_json);
  const score = data.health_score.overall_score;

  return (
    <div className="p-8">
      <div className="flex justify-between items-center mb-6">
        <h1 className="text-3xl font-bold">Business Health Score</h1>
        <DatasetSelector selectedDataset={selectedDataset} setSelectedDataset={setSelectedDataset} />
      </div>
      
      {data.health_score.alerts.length > 0 && (
        <div className="bg-red-900/50 border border-red-500 text-red-200 p-4 rounded-lg mb-6 shadow-lg">
          <h3 className="font-bold mb-2">CRITICAL ALERTS:</h3>
          <ul className="list-disc pl-5">
            {data.health_score.alerts.map((alert, idx) => <li key={idx}>{alert}</li>)}
          </ul>
        </div>
      )}

      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6 mb-8">
        
        {/* Massive Gauge / Number */}
        <div className="bg-gray-800 p-6 rounded-lg shadow-lg col-span-1 flex flex-col items-center justify-center text-center">
          <h2 className="text-xl font-bold mb-4 text-gray-400">Overall Health</h2>
          <div className={`text-7xl font-black mb-2 ${
            score > 80 ? 'text-green-400' : score > 50 ? 'text-yellow-400' : 'text-red-500'
          }`}>
            {score.toFixed(1)}
          </div>
          <p className="text-gray-400 font-bold tracking-widest">/ 100</p>
        </div>

        {/* Radar Chart */}
        <div className="bg-white p-4 rounded-lg shadow-lg col-span-2">
           <Plot
            data={radarData.data}
            layout={{...radarData.layout, autosize: true, height: 400}}
            useResizeHandler={true}
            style={{width: '100%', height: '100%'}}
          />
        </div>
      </div>

      <h2 className="text-2xl font-bold mb-4">Pillar Breakdown</h2>
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-5 gap-4">
        {data.health_score.categories.map((cat, idx) => (
          <div key={idx} className="bg-gray-800 p-4 rounded-lg shadow border border-gray-700">
            <h3 className="text-lg font-bold text-blue-300 mb-1">{cat.name}</h3>
            <p className="text-sm text-gray-400 mb-3">Weight: {cat.weight * 100}%</p>
            
            <div className="flex items-end justify-between">
              <span className={`text-3xl font-bold ${cat.score < 50 ? 'text-red-400' : 'text-white'}`}>
                {cat.score.toFixed(0)}
              </span>
              <span className="text-sm text-gray-500 mb-1">/ 100</span>
            </div>
            
            {/* Tiny progress bar */}
            <div className="w-full bg-gray-700 h-2 mt-3 rounded-full overflow-hidden">
              <div 
                className={`h-full ${cat.score < 50 ? 'bg-red-500' : 'bg-blue-500'}`} 
                style={{ width: `${cat.score}%` }} 
              />
            </div>
          </div>
        ))}
      </div>

    </div>
  );
}
