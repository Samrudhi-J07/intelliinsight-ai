import React, { useState, useEffect } from 'react';
import axios from 'axios';
import { X, Activity, AlertTriangle, CheckCircle, BarChart2 } from 'lucide-react';
import { LottieProcessingPopup } from './ui/PremiumPopups';

const API_URL = 'https://intelliinsight-api.onrender.com/api';

export default function DataProfiler({ datasetName, onClose }) {
  const [profile, setProfile] = useState(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    if (datasetName) {
      setLoading(true);
      axios.get(`${API_URL}/profiling/${encodeURIComponent(datasetName)}`)
        .then(res => setProfile(res.data))
        .catch(err => console.error("Failed to load profile:", err))
        .finally(() => setLoading(false));
    }
  }, [datasetName]);

  if (!datasetName) return null;

  return (
    <div className="fixed inset-y-0 right-0 w-[450px] bg-slate-900 border-l border-white/10 shadow-2xl z-[100] flex flex-col transform transition-transform animate-slide-in-right">
      <div className="p-4 border-b border-white/10 bg-gradient-to-br from-indigo-900 to-purple-900 flex justify-between items-center text-white">
        <div className="flex items-center gap-2">
          <Activity size={20} className="text-purple-300" />
          <div>
            <h3 className="font-bold">Data Quality Profile</h3>
            <p className="text-xs text-indigo-200">{datasetName}</p>
          </div>
        </div>
        <button onClick={onClose} className="p-1.5 bg-white/10 hover:bg-red-500/80 rounded-lg transition-colors">
          <X size={16} />
        </button>
      </div>

      <div className="flex-1 overflow-y-auto p-5 custom-scrollbar bg-slate-950 text-gray-200">
        {loading ? (
          <LottieProcessingPopup message="Profiling Dataset..." subMessage="Analyzing columns, types, and quality metrics..." />
        ) : profile ? (
          <div className="space-y-6 animate-fade-in">
            {/* Overall Score */}
            <div className="bg-slate-800 border border-white/10 rounded-xl p-5 text-center shadow-lg relative overflow-hidden">
              <div className="absolute top-0 right-0 w-32 h-32 bg-indigo-500/10 rounded-full blur-3xl"></div>
              <div className="absolute bottom-0 left-0 w-32 h-32 bg-purple-500/10 rounded-full blur-3xl"></div>
              
              <h4 className="text-sm font-semibold text-slate-400 mb-2 relative z-10">Overall Data Quality</h4>
              <div className="text-5xl font-black text-transparent bg-clip-text bg-gradient-to-r from-indigo-400 to-purple-400 relative z-10 mb-2">
                {profile.overall_quality}%
              </div>
              <div className="flex justify-center gap-4 text-xs font-medium text-slate-300 relative z-10">
                <span>Rows: {profile.row_count.toLocaleString()}</span>
                <span>Columns: {profile.column_count}</span>
              </div>
            </div>

            {/* Column Stats */}
            <div>
              <h4 className="text-sm font-semibold text-white mb-3 flex items-center gap-2">
                <BarChart2 size={16} className="text-indigo-400"/> Column Analytics
              </h4>
              <div className="space-y-3">
                {profile.columns.map((col, idx) => (
                  <div key={idx} className="bg-slate-800 border border-white/5 rounded-lg p-4 hover:border-indigo-500/30 transition-colors">
                    <div className="flex justify-between items-center mb-2">
                      <span className="font-bold text-indigo-300 text-sm">{col.name}</span>
                      <span className="text-[10px] uppercase bg-black/30 px-2 py-0.5 rounded text-gray-400 font-mono">{col.type}</span>
                    </div>
                    
                    <div className="grid grid-cols-2 gap-2 text-xs mb-3">
                      <div className="bg-slate-900/50 p-2 rounded">
                        <span className="text-gray-500 block mb-0.5">Missing Values</span>
                        <span className={`font-semibold ${col.null_count > 0 ? 'text-yellow-400 flex items-center gap-1' : 'text-green-400'}`}>
                          {col.null_count > 0 ? <AlertTriangle size={12}/> : <CheckCircle size={12}/>} 
                          {col.null_count}
                        </span>
                      </div>
                      <div className="bg-slate-900/50 p-2 rounded">
                        <span className="text-gray-500 block mb-0.5">Unique Values</span>
                        <span className="font-semibold text-white">{col.unique_count.toLocaleString()}</span>
                      </div>
                    </div>

                    {col.mean !== null && (
                      <div className="bg-indigo-900/20 border border-indigo-500/20 rounded p-2 text-xs flex justify-between">
                        <div>
                          <span className="text-indigo-300/70 block text-[10px] mb-0.5">Mean</span>
                          <span className="font-mono text-indigo-100">{col.mean.toFixed(2)}</span>
                        </div>
                        <div>
                          <span className="text-indigo-300/70 block text-[10px] mb-0.5">Min</span>
                          <span className="font-mono text-indigo-100">{col.min}</span>
                        </div>
                        <div>
                          <span className="text-indigo-300/70 block text-[10px] mb-0.5">Max</span>
                          <span className="font-mono text-indigo-100">{col.max}</span>
                        </div>
                      </div>
                    )}
                  </div>
                ))}
              </div>
            </div>
          </div>
        ) : (
          <div className="text-center text-gray-500 mt-10">No profile data available.</div>
        )}
      </div>
    </div>
  );
}
