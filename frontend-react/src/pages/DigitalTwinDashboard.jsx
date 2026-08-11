import React, { useState } from 'react';
import { Network, Play, Settings, AlertTriangle, CheckCircle, Clock } from 'lucide-react';
import DatasetSelector from '../components/DatasetSelector';

export default function DigitalTwinDashboard() {
  const [config, setConfig] = useState({
    supplier_capacity: 5,
    supplier_time: 2,
    mfg_capacity: 3,
    mfg_time: 5,
    dist_capacity: 4,
    dist_time: 3,
    arrival_rate: 1.5,
    simulation_time: 100
  });

  const [results, setResults] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');
  const [selectedDataset, setSelectedDataset] = useState('');

  const handleChange = (e) => {
    setConfig({
      ...config,
      [e.target.name]: parseFloat(e.target.value) || 0
    });
  };

  const runSimulation = async () => {
    setLoading(true);
    setError('');
    try {
      const res = await fetch(`https://intelliinsight-api.onrender.com/api/twin/simulate?dataset=${encodeURIComponent(selectedDataset)}`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
          'Authorization': `Bearer ${localStorage.getItem('token')}`
        },
        body: JSON.stringify(config)
      });
      const data = await res.json();
      if (!res.ok) throw new Error(data.detail);
      setResults(data);
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  };

  const getStatusColor = (status) => {
    if (status === 'Critical Bottleneck') return 'text-red-400 bg-red-900/50 border-red-500';
    if (status === 'Warning') return 'text-yellow-400 bg-yellow-900/50 border-yellow-500';
    return 'text-green-400 bg-green-900/50 border-green-500';
  };

  return (
    <div className="p-8">
      <div className="flex justify-between items-center mb-6">
        <h1 className="text-3xl font-bold flex items-center gap-3">
          <Network size={32} className="text-purple-400" />
          Process Digital Twin
        </h1>
        <DatasetSelector selectedDataset={selectedDataset} setSelectedDataset={setSelectedDataset} />
      </div>
      
      <p className="text-gray-400 mb-8 max-w-4xl">
        Simulate your business processes using the underlying SimPy discrete-event simulation engine.
        Modify capacities and processing times below to identify process bottlenecks and optimize resource allocation.
      </p>

      {error && <div className="bg-red-900/50 border border-red-500 text-red-300 p-4 rounded mb-6">{error}</div>}

      <div className="grid grid-cols-1 lg:grid-cols-3 gap-8">
        
        {/* Controls */}
        <div className="bg-gray-800 p-6 rounded-xl border border-gray-700 shadow-xl col-span-1 h-fit">
          <h2 className="text-xl font-bold mb-4 flex items-center gap-2">
            <Settings size={20} className="text-purple-400" />
            Node Configuration
          </h2>
          
          <div className="space-y-4">
            <div>
              <h3 className="text-sm font-semibold text-gray-300 mb-2 border-b border-gray-700 pb-1">Supplier Stage</h3>
              <div className="flex gap-4">
                <div className="flex-1">
                  <label className="block text-xs text-gray-400">Capacity</label>
                  <input type="number" name="supplier_capacity" value={config.supplier_capacity} onChange={handleChange} className="w-full bg-gray-900 border border-gray-700 rounded p-1.5 text-sm" />
                </div>
                <div className="flex-1">
                  <label className="block text-xs text-gray-400">Time (units)</label>
                  <input type="number" name="supplier_time" value={config.supplier_time} onChange={handleChange} className="w-full bg-gray-900 border border-gray-700 rounded p-1.5 text-sm" />
                </div>
              </div>
            </div>

            <div>
              <h3 className="text-sm font-semibold text-gray-300 mb-2 border-b border-gray-700 pb-1">Manufacturing Stage</h3>
              <div className="flex gap-4">
                <div className="flex-1">
                  <label className="block text-xs text-gray-400">Capacity</label>
                  <input type="number" name="mfg_capacity" value={config.mfg_capacity} onChange={handleChange} className="w-full bg-gray-900 border border-gray-700 rounded p-1.5 text-sm" />
                </div>
                <div className="flex-1">
                  <label className="block text-xs text-gray-400">Time (units)</label>
                  <input type="number" name="mfg_time" value={config.mfg_time} onChange={handleChange} className="w-full bg-gray-900 border border-gray-700 rounded p-1.5 text-sm" />
                </div>
              </div>
            </div>

            <div>
              <h3 className="text-sm font-semibold text-gray-300 mb-2 border-b border-gray-700 pb-1">Distribution Stage</h3>
              <div className="flex gap-4">
                <div className="flex-1">
                  <label className="block text-xs text-gray-400">Capacity</label>
                  <input type="number" name="dist_capacity" value={config.dist_capacity} onChange={handleChange} className="w-full bg-gray-900 border border-gray-700 rounded p-1.5 text-sm" />
                </div>
                <div className="flex-1">
                  <label className="block text-xs text-gray-400">Time (units)</label>
                  <input type="number" name="dist_time" value={config.dist_time} onChange={handleChange} className="w-full bg-gray-900 border border-gray-700 rounded p-1.5 text-sm" />
                </div>
              </div>
            </div>

            <button 
              onClick={runSimulation}
              disabled={loading}
              className="w-full mt-4 bg-purple-600 hover:bg-purple-700 text-white font-bold py-2 px-4 rounded transition-colors flex items-center justify-center gap-2"
            >
              {loading ? <Clock size={18} className="animate-spin" /> : <Play size={18} />}
              {loading ? "Running Simulation..." : "Run Digital Twin Simulation"}
            </button>
          </div>
        </div>

        {/* Results */}
        <div className="lg:col-span-2 flex flex-col gap-6">
          {results ? (
            <>
              {results.recommendation.includes("CRITICAL") ? (
                <div className="bg-red-900/40 border border-red-500 p-4 rounded-xl flex items-start gap-3">
                  <AlertTriangle className="text-red-400 shrink-0" />
                  <div>
                    <h3 className="text-red-400 font-bold">Action Required</h3>
                    <p className="text-red-200">{results.recommendation}</p>
                  </div>
                </div>
              ) : (
                <div className="bg-green-900/40 border border-green-500 p-4 rounded-xl flex items-start gap-3">
                  <CheckCircle className="text-green-400 shrink-0" />
                  <div>
                    <h3 className="text-green-400 font-bold">Process Optimal</h3>
                    <p className="text-green-200">{results.recommendation}</p>
                  </div>
                </div>
              )}

              <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
                {Object.entries(results.metrics).map(([nodeName, data]) => (
                  <div key={nodeName} className="bg-gray-800 border border-gray-700 rounded-xl p-5 shadow-lg">
                    <h3 className="font-bold text-lg mb-4 text-purple-300">{nodeName}</h3>
                    
                    <div className="space-y-3 text-sm">
                      <div className="flex justify-between">
                        <span className="text-gray-400">Items Processed</span>
                        <span className="font-mono text-white">{data.processed}</span>
                      </div>
                      <div className="flex justify-between">
                        <span className="text-gray-400">Avg Wait Time</span>
                        <span className="font-mono text-white">{data.avg_wait_time}s</span>
                      </div>
                      <div className="flex justify-between">
                        <span className="text-gray-400">Utilization</span>
                        <span className="font-mono text-white">{data.utilization}%</span>
                      </div>
                    </div>
                    
                    <div className={`mt-4 text-center text-xs py-1.5 px-3 rounded-full border ${getStatusColor(data.status)}`}>
                      {data.status}
                    </div>
                  </div>
                ))}
              </div>
            </>
          ) : (
            <div className="bg-gray-800/50 border border-gray-700 border-dashed rounded-xl p-12 text-center text-gray-500 h-full flex flex-col items-center justify-center">
              <Network size={48} className="mb-4 opacity-50" />
              <p>Configure process nodes and click Run to execute the simulation.</p>
            </div>
          )}
        </div>
      </div>
    </div>
  );
}
