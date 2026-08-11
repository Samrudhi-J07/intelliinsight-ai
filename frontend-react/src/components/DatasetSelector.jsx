import React, { useState, useEffect } from 'react';
import { RefreshCw, AlertTriangle } from 'lucide-react';

export default function DatasetSelector({ selectedDataset, setSelectedDataset }) {
  const [datasets, setDatasets] = useState([]);
  const [error, setError] = useState(false);
  const [loading, setLoading] = useState(true);

  const fetchDatasets = () => {
    setLoading(true);
    setError(false);
    fetch('https://intelliinsight-api.onrender.com/api/datasets/available')
      .then(res => {
        if (!res.ok) throw new Error("Server error");
        return res.json();
      })
      .then(data => {
        setDatasets(data);
        if (data.length > 0 && !selectedDataset) {
          setSelectedDataset(data[0]);
        }
        setLoading(false);
      })
      .catch(err => {
        console.error(err);
        setError(true);
        setLoading(false);
      });
  };

  useEffect(() => {
    fetchDatasets();
  }, []);

  if (loading) {
    return (
      <div className="mb-6 flex items-center bg-gray-900/50 p-3 rounded-lg border border-gray-700 w-fit animate-pulse">
        <div className="h-4 w-24 bg-gray-700 rounded mr-3"></div>
        <div className="h-8 w-32 bg-gray-700 rounded"></div>
      </div>
    );
  }

  if (error) {
    return (
      <div className="mb-6 flex items-center bg-rose-900/20 p-3 rounded-lg border border-rose-500/50 w-fit text-rose-400">
        <AlertTriangle size={18} className="mr-2" />
        <span className="text-sm font-semibold mr-3">Failed to load datasets</span>
        <button onClick={fetchDatasets} className="flex items-center hover:text-white transition-colors">
          <RefreshCw size={14} className="mr-1" /> Retry
        </button>
      </div>
    );
  }

  if (datasets.length === 0) {
    return (
      <div className="mb-6 flex items-center bg-amber-900/20 p-3 rounded-lg border border-amber-500/50 w-fit text-amber-400 text-sm font-semibold">
        No datasets available. Please upload data.
      </div>
    );
  }

  return (
    <div className="mb-6 flex items-center bg-gray-900/50 p-3 rounded-lg border border-gray-700 w-fit">
      <label className="text-gray-400 mr-3 text-sm font-semibold uppercase tracking-wider">Active Dataset:</label>
      <select 
        value={selectedDataset || datasets[0]} 
        onChange={e => setSelectedDataset(e.target.value)}
        className="bg-gray-800 border border-gray-600 text-white rounded p-2 text-sm focus:outline-none focus:border-blue-500 cursor-pointer hover:bg-gray-700 transition-colors"
      >
        {datasets.map(d => <option key={d} value={d}>{d}</option>)}
      </select>
    </div>
  );
}
