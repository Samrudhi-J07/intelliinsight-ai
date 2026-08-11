import React, { useState, useEffect } from 'react';
import Plot from 'react-plotly.js';
import DatasetSelector from '../components/DatasetSelector';

export default function ForecastingDashboard() {
  const [data, setData] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);
  const [selectedDataset, setSelectedDataset] = useState('');

  useEffect(() => {
    if (!selectedDataset) return;
    
    setLoading(true);
    fetch(`https://intelliinsight-api.onrender.com/api/forecasting/run?dataset=${encodeURIComponent(selectedDataset)}`)
      .then(async res => {
        if (!res.ok) {
          const errData = await res.json().catch(() => ({}));
          throw new Error(errData.detail || `Server error: ${res.status}`);
        }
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
    <div className="p-8 h-full flex flex-col gap-6">
      <div className="flex justify-between items-center">
        <h1 className="text-3xl font-bold text-white">Forecasting Dashboard</h1>
      </div>
      <div className="w-full h-32 bg-slate-800/50 animate-pulse rounded-xl border border-slate-700/50"></div>
      <div className="w-full flex-1 bg-slate-800/50 animate-pulse rounded-xl border border-slate-700/50"></div>
    </div>
  );
  
  if (error) return (
    <div className="p-8 flex flex-col gap-6 h-full">
      <div className="flex justify-between items-center">
        <h1 className="text-3xl font-bold text-white">Forecasting Dashboard</h1>
        <DatasetSelector selectedDataset={selectedDataset} setSelectedDataset={setSelectedDataset} />
      </div>
      <div className="p-6 bg-rose-900/20 border border-rose-500/50 rounded-xl text-rose-400 font-medium">
        Error: {error}
      </div>
    </div>
  );

  if (!data) return (
    <div className="p-8 flex flex-col gap-6 h-full">
      <div className="flex justify-between items-center">
        <h1 className="text-3xl font-bold text-white">Forecasting Dashboard</h1>
        <DatasetSelector selectedDataset={selectedDataset} setSelectedDataset={setSelectedDataset} />
      </div>
      <div className="flex-1 flex items-center justify-center border-2 border-dashed border-slate-700 rounded-xl">
        <p className="text-slate-400 font-medium">Please select a dataset to run forecasting.</p>
      </div>
    </div>
  );

  const plotData = JSON.parse(data.plotly_json);

  return (
    <div className="p-8 h-full flex flex-col gap-6">
      <div className="flex justify-between items-center">
        <div className="flex gap-6 items-center">
          <h1 className="text-3xl font-bold text-white">Forecasting Dashboard</h1>
          <DatasetSelector selectedDataset={selectedDataset} setSelectedDataset={setSelectedDataset} />
        </div>
        <div className="bg-emerald-900/30 border border-emerald-500/50 px-4 py-2 rounded-full text-emerald-400 text-sm font-semibold flex items-center gap-2">
          <div className="w-2 h-2 rounded-full bg-emerald-400 animate-pulse"></div>
          AutoML Live
        </div>
      </div>
      
      <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
        <div className="bg-slate-800 border border-slate-700 hover:border-indigo-500/50 rounded-xl p-6 transition-all duration-300 hover:shadow-lg hover:-translate-y-1">
          <h2 className="text-sm font-semibold text-slate-400 uppercase tracking-wider mb-2">Selected Algorithm</h2>
          <p className="text-3xl font-bold text-transparent bg-clip-text bg-gradient-to-r from-indigo-400 to-purple-400">{data.best_model}</p>
        </div>
        
        <div className="bg-slate-800 border border-slate-700 hover:border-indigo-500/50 rounded-xl p-6 transition-all duration-300 hover:shadow-lg hover:-translate-y-1">
          <h2 className="text-sm font-semibold text-slate-400 uppercase tracking-wider mb-2">Validation MAPE (Error)</h2>
          <p className="text-3xl font-bold text-sky-400">{(data.accuracy.mape * 100).toFixed(2)}%</p>
          <div className="mt-4 h-1.5 w-full bg-slate-700 rounded-full overflow-hidden">
            <div className="h-full bg-sky-400 rounded-full" style={{ width: `${100 - (data.accuracy.mape * 100)}%` }}></div>
          </div>
        </div>
      </div>

      <div className="flex-1 bg-slate-800 border border-slate-700 rounded-xl p-4 shadow-sm min-h-[500px]">
        <Plot
          data={plotData.data}
          layout={{
            ...plotData.layout, 
            width: undefined, 
            height: undefined, 
            autosize: true,
            paper_bgcolor: 'transparent',
            plot_bgcolor: 'transparent',
            font: { color: '#94a3b8' },
            margin: { t: 40, r: 20, l: 40, b: 40 },
            xaxis: { ...plotData.layout.xaxis, gridcolor: '#334155', zerolinecolor: '#334155' },
            yaxis: { ...plotData.layout.yaxis, gridcolor: '#334155', zerolinecolor: '#334155' }
          }}
          useResizeHandler={true}
          style={{width: '100%', height: '100%'}}
        />
      </div>
    </div>
  );
}
