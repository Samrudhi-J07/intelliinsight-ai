import React, { useState } from 'react';
import Plot from 'react-plotly.js';
import DatasetSelector from '../components/DatasetSelector';

export default function SimulationDashboard() {
  const [data, setData] = useState(null);
  const [loading, setLoading] = useState(false);
  const [selectedDataset, setSelectedDataset] = useState('');
  
  // Scenario Form State
  const [price, setPrice] = useState(1.10); // 10% increase
  const [marketing, setMarketing] = useState(1.0); // No change

  const runSimulation = () => {
    setLoading(true);
    fetch('https://intelliinsight-api.onrender.com/api/simulation/run', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        scenario: {
          name: "Custom Strategic Scenario",
          variables: { price: parseFloat(price), marketing: parseFloat(marketing) },
          impact_metrics: ["revenue", "profit"],
          iterations: 1000
        },
        dataset: selectedDataset || undefined
      })
    })
    .then(res => {
      if (!res.ok) {
        throw new Error(`HTTP error! status: ${res.status}`);
      }
      return res.json();
    })
    .then(resData => {
      setData(resData);
    })
    .catch(err => {
      console.error("Simulation failed:", err);
      alert("Simulation failed: " + err.message);
    })
    .finally(() => {
      setLoading(false);
    });
  };

  return (
    <div className="p-8">
      <div className="flex justify-between items-center mb-6">
        <h1 className="text-3xl font-bold">What-If Monte Carlo Simulation</h1>
        <DatasetSelector selectedDataset={selectedDataset} setSelectedDataset={setSelectedDataset} />
      </div>
      
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6 mb-8">
        
        {/* Controls */}
        <div className="bg-gray-800 p-6 rounded-lg shadow-lg col-span-1">
          <h2 className="text-xl font-bold mb-4 text-blue-400">Scenario Variables</h2>
          
          <div className="mb-4">
            <label className="block text-sm font-medium mb-1">Price Multiplier ({price}x)</label>
            <input 
              type="range" min="0.5" max="1.5" step="0.05" 
              value={price} onChange={(e) => setPrice(e.target.value)}
              className="w-full"
            />
            <p className="text-xs text-gray-400 mt-1">E.g., 1.10 = 10% Price Increase</p>
          </div>

          <div className="mb-6">
            <label className="block text-sm font-medium mb-1">Marketing Spend ({marketing}x)</label>
            <input 
              type="range" min="0.5" max="2.0" step="0.1" 
              value={marketing} onChange={(e) => setMarketing(e.target.value)}
              className="w-full"
            />
            <p className="text-xs text-gray-400 mt-1">E.g., 1.50 = 50% More Marketing</p>
          </div>

          <button 
            onClick={runSimulation}
            disabled={loading}
            className="w-full bg-blue-600 hover:bg-blue-700 text-white font-bold py-2 px-4 rounded transition-colors"
          >
            {loading ? "Running 1,000 Iterations..." : "Run Simulation"}
          </button>
        </div>

        {/* Insights */}
        {data && (
          <div className="bg-gray-800 p-6 rounded-lg shadow-lg col-span-2 grid grid-cols-2 gap-4">
            <div className="col-span-2">
              <h2 className="text-xl font-bold mb-2 text-green-400">Simulation Insights</h2>
              <p className="text-gray-300 italic mb-4">"{data.result.insights.risk_assessment}"</p>
            </div>
            
            <div className="bg-gray-700 p-4 rounded">
              <h3 className="text-sm text-gray-400 font-bold uppercase tracking-wider">Expected Revenue</h3>
              <p className="text-2xl font-bold text-white">${data.result.insights.expected_case.revenue.toLocaleString(undefined, {maximumFractionDigits:0})}</p>
            </div>
            
            <div className="bg-gray-700 p-4 rounded">
              <h3 className="text-sm text-gray-400 font-bold uppercase tracking-wider">Worst Case Revenue (95% CI)</h3>
              <p className="text-2xl font-bold text-red-400">${data.result.insights.worst_case.revenue.toLocaleString(undefined, {maximumFractionDigits:0})}</p>
            </div>
          </div>
        )}
      </div>

      {/* Plotly Bell Curve */}
      {data && (
        <div className="bg-white p-4 rounded-lg shadow-lg">
           <Plot
            data={JSON.parse(data.plotly_json).data}
            layout={{...JSON.parse(data.plotly_json).layout, autosize: true, height: 500}}
            useResizeHandler={true}
            style={{width: '100%', height: '100%'}}
          />
        </div>
      )}

    </div>
  );
}
