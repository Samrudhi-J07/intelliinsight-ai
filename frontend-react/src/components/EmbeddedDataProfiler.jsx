import React, { useState, useEffect } from 'react';
import axios from 'axios';
import { Activity, AlertTriangle, CheckCircle, Database } from 'lucide-react';
import { ResponsiveContainer, BarChart, Bar, XAxis, Tooltip, CartesianGrid } from 'recharts';
import { LottieProcessingPopup } from './ui/PremiumPopups';

const API_URL = 'https://intelliinsight-api.onrender.com/api';

export default function EmbeddedDataProfiler({ datasetName }) {
  const [profile, setProfile] = useState(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    if (datasetName && datasetName !== 'current_dataset') {
      setLoading(true);
      axios.get(`${API_URL}/profiling/${encodeURIComponent(datasetName)}`)
        .then(res => setProfile(res.data))
        .catch(err => {
          console.error("Failed to load profile:", err);
          setProfile(null);
        })
        .finally(() => setLoading(false));
    } else {
      setLoading(false);
      setProfile(null);
    }
  }, [datasetName]);

  if (loading) {
    return (
      <div className="bg-slate-800/50 border border-white/10 rounded-2xl p-6 shadow-xl mb-8 flex items-center justify-center min-h-[200px]">
        <div className="flex items-center gap-3 text-indigo-400">
          <Activity className="animate-spin" /> Profiling Dataset...
        </div>
      </div>
    );
  }

  if (!profile) {
    return (
      <div className="bg-slate-800/50 border border-white/10 rounded-2xl p-6 shadow-xl mb-8 flex flex-col items-center justify-center min-h-[200px] text-slate-500">
        <Database size={48} className="mb-4 opacity-50" />
        <p>No dataset loaded for profiling.</p>
        <p className="text-sm">Upload a dataset to see the Data Quality Score and Insights.</p>
      </div>
    );
  }

  const totalMissing = profile.columns.reduce((acc, col) => acc + col.null_count, 0);
  const missingPct = ((totalMissing / (profile.row_count * profile.column_count)) * 100).toFixed(1);
  const duplicates = 0; // Mocking duplicates for now as backend might not return it
  
  // Data for distribution (mocking based on column types)
  const typeDistribution = profile.columns.reduce((acc, col) => {
    acc[col.type] = (acc[col.type] || 0) + 1;
    return acc;
  }, {});
  
  const chartData = Object.keys(typeDistribution).map(key => ({
    name: key,
    count: typeDistribution[key]
  }));

  return (
    <div className="bg-slate-800/50 border border-white/10 rounded-2xl shadow-2xl mb-8 overflow-hidden">
      {/* Header */}
      <div className="px-6 py-4 border-b border-white/10 bg-gradient-to-r from-slate-900 to-indigo-900/40 flex items-center gap-3">
        <div className="p-2 bg-indigo-500/20 rounded-lg">
          <Activity size={20} className="text-indigo-400" />
        </div>
        <h2 className="text-xl font-bold text-white">Data Quality & Profiling</h2>
      </div>

      <div className="p-6">
        {/* Top Metrics Row */}
        <div className="grid grid-cols-2 md:grid-cols-4 gap-4 mb-8">
          <div className="bg-slate-900/60 border border-white/5 rounded-xl p-4 flex flex-col items-center justify-center relative overflow-hidden group">
            <div className="absolute inset-0 bg-indigo-500/10 opacity-0 group-hover:opacity-100 transition-opacity"></div>
            <span className="text-slate-400 text-sm font-medium mb-1">Total Rows</span>
            <span className="text-3xl font-black text-white">{profile.row_count.toLocaleString()}</span>
          </div>
          
          <div className="bg-slate-900/60 border border-white/5 rounded-xl p-4 flex flex-col items-center justify-center relative overflow-hidden group">
            <div className="absolute inset-0 bg-purple-500/10 opacity-0 group-hover:opacity-100 transition-opacity"></div>
            <span className="text-slate-400 text-sm font-medium mb-1">Total Columns</span>
            <span className="text-3xl font-black text-white">{profile.column_count}</span>
          </div>
          
          <div className="bg-slate-900/60 border border-white/5 rounded-xl p-4 flex flex-col items-center justify-center relative overflow-hidden group">
            <div className="absolute inset-0 bg-red-500/10 opacity-0 group-hover:opacity-100 transition-opacity"></div>
            <span className="text-slate-400 text-sm font-medium mb-1">Missing Values</span>
            <span className={`text-3xl font-black ${parseFloat(missingPct) > 5 ? 'text-red-400' : 'text-green-400'}`}>{missingPct}%</span>
          </div>
          
          <div className="bg-slate-900/60 border border-white/5 rounded-xl p-4 flex flex-col items-center justify-center relative overflow-hidden group">
            <div className="absolute inset-0 bg-emerald-500/10 opacity-0 group-hover:opacity-100 transition-opacity"></div>
            <span className="text-slate-400 text-sm font-medium mb-1">Overall Quality</span>
            <span className="text-3xl font-black text-emerald-400">{profile.overall_quality}%</span>
          </div>
        </div>

        {/* Detailed Layout */}
        <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
          
          {/* Column Details */}
          <div className="lg:col-span-2">
            <h3 className="text-sm font-bold text-slate-300 uppercase tracking-wider mb-4 border-b border-white/10 pb-2">Column Details</h3>
            <div className="space-y-3 max-h-[300px] overflow-y-auto custom-scrollbar pr-2">
              {profile.columns.map((col, idx) => (
                <div key={idx} className="bg-slate-900/40 border border-white/5 rounded-lg p-3 hover:bg-slate-800 transition-colors flex items-center justify-between">
                  <div className="flex items-center gap-3 w-1/3">
                    <span className="font-semibold text-indigo-300 truncate" title={col.name}>{col.name}</span>
                  </div>
                  <div className="w-1/4">
                    <span className="text-[10px] uppercase bg-slate-800 text-slate-400 px-2 py-1 rounded font-mono border border-white/5">{col.type}</span>
                  </div>
                  <div className="w-1/4 text-xs text-slate-300">
                    {col.unique_count.toLocaleString()} unique
                  </div>
                  <div className="w-1/4 flex justify-end">
                    {col.null_count > 0 ? (
                      <span className="flex items-center gap-1.5 text-xs font-medium text-amber-400 bg-amber-400/10 px-2 py-1 rounded-full border border-amber-400/20">
                        <AlertTriangle size={12} /> {col.null_count} missing
                      </span>
                    ) : (
                      <span className="flex items-center gap-1.5 text-xs font-medium text-emerald-400 bg-emerald-400/10 px-2 py-1 rounded-full border border-emerald-400/20">
                        <CheckCircle size={12} /> Complete
                      </span>
                    )}
                  </div>
                </div>
              ))}
            </div>
          </div>
          
          {/* Distribution Visuals */}
          <div className="lg:col-span-1 bg-slate-900/40 border border-white/5 rounded-xl p-4 flex flex-col">
            <h3 className="text-sm font-bold text-slate-300 uppercase tracking-wider mb-4">Data Types</h3>
            <div className="flex-1 min-h-[200px]">
              <ResponsiveContainer width="100%" height="100%">
                <BarChart data={chartData} margin={{ top: 10, right: 10, left: -20, bottom: 0 }}>
                  <CartesianGrid strokeDasharray="3 3" stroke="#334155" vertical={false} />
                  <XAxis dataKey="name" stroke="#94a3b8" fontSize={10} tickLine={false} axisLine={false} />
                  <Tooltip 
                    cursor={{fill: 'rgba(255,255,255,0.05)'}}
                    contentStyle={{ backgroundColor: '#1e293b', border: '1px solid rgba(255,255,255,0.1)', borderRadius: '8px' }}
                  />
                  <Bar dataKey="count" fill="#8b5cf6" radius={[4, 4, 0, 0]} />
                </BarChart>
              </ResponsiveContainer>
            </div>
            <div className="mt-4 pt-4 border-t border-white/10 text-xs text-slate-400 flex justify-between">
              <span>Est. Memory Usage</span>
              <span className="font-mono text-indigo-300">~{(profile.row_count * profile.column_count * 8 / 1024 / 1024).toFixed(2)} MB</span>
            </div>
          </div>
          
        </div>
      </div>
    </div>
  );
}
