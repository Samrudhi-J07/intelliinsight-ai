import React, { useState, useEffect } from 'react';
import Plot from 'react-plotly.js';
import { Lightbulb, AlertTriangle, TrendingUp, DollarSign, Target, CheckCircle, ArrowRight } from 'lucide-react';

export default function RecommendationDashboard() {
  const [data, setData] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);

  useEffect(() => {
    fetch('https://intelliinsight-api.onrender.com/api/recommendations/generate')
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
      })
      .catch(err => {
        setError(err.message || "Network Error: Could not connect to backend");
        setLoading(false);
      });
  }, []);

  if (loading) return (
    <div className="p-8 h-full flex flex-col gap-6 relative z-0">
      <div className="absolute top-[-10%] left-[-10%] w-[40%] h-[40%] rounded-full bg-yellow-500/10 blur-[120px] -z-10 pointer-events-none"></div>
      <div className="flex items-center gap-5 mb-4 bg-slate-900/40 p-6 rounded-2xl border border-white/5 backdrop-blur-xl">
        <div className="p-4 bg-gradient-to-br from-yellow-500 to-amber-600 rounded-2xl shadow-[0_0_20px_rgba(234,179,8,0.4)]">
          <Lightbulb size={32} className="text-white" />
        </div>
        <div>
          <h1 className="text-3xl font-black text-transparent bg-clip-text bg-gradient-to-r from-white to-slate-400">Strategic Recommendations</h1>
          <p className="text-yellow-200/80 mt-1 font-medium">Generating AI-driven strategies...</p>
        </div>
      </div>
      <div className="w-full h-32 bg-slate-800/50 animate-pulse rounded-2xl border border-white/5"></div>
      <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
         <div className="w-full h-96 bg-slate-800/50 animate-pulse rounded-2xl border border-white/5"></div>
         <div className="w-full h-96 bg-slate-800/50 animate-pulse rounded-2xl border border-white/5"></div>
      </div>
    </div>
  );
  
  if (error) return (
    <div className="p-8 h-full flex flex-col gap-6 relative z-0">
      <div className="flex items-center gap-5 mb-4 bg-slate-900/40 p-6 rounded-2xl border border-white/5 backdrop-blur-xl">
        <div className="p-4 bg-gradient-to-br from-yellow-500 to-amber-600 rounded-2xl">
          <Lightbulb size={32} className="text-white" />
        </div>
        <div>
          <h1 className="text-3xl font-black text-transparent bg-clip-text bg-gradient-to-r from-white to-slate-400">Strategic Recommendations</h1>
        </div>
      </div>
      <div className="p-6 bg-rose-900/20 border border-rose-500/50 rounded-2xl flex items-center gap-4 text-rose-400 font-medium">
        <AlertTriangle size={24} />
        {error}
      </div>
    </div>
  );

  if (!data) return null;

  const impactMatrix = JSON.parse(data.impact_matrix_json);
  const priorityHeatmap = JSON.parse(data.priority_heatmap_json);

  const getChartLayout = (baseLayout) => ({
    ...baseLayout,
    autosize: true,
    paper_bgcolor: 'transparent',
    plot_bgcolor: 'transparent',
    font: { color: '#94a3b8', family: 'Inter, sans-serif' },
    margin: { l: 50, r: 20, t: 50, b: 60 },
    legend: {
      orientation: 'h',
      yanchor: 'top',
      y: -0.2,
      xanchor: 'center',
      x: 0.5,
      font: { size: 10 }
    },
    coloraxis: {
      ...baseLayout.coloraxis,
      colorbar: {
        ...baseLayout.coloraxis?.colorbar,
        thickness: 10,
        len: 0.8
      }
    }
  });

  return (
    <div className="p-8 flex flex-col gap-8 relative z-0 max-w-7xl mx-auto">
      {/* Ambient background glow */}
      <div className="absolute top-0 left-0 w-full h-full overflow-hidden -z-10 pointer-events-none">
        <div className="absolute top-[-10%] left-[-10%] w-[40%] h-[40%] rounded-full bg-yellow-500/10 blur-[120px]"></div>
        <div className="absolute bottom-[20%] right-[-10%] w-[40%] h-[40%] rounded-full bg-emerald-600/10 blur-[120px]"></div>
      </div>

      <div className="flex items-center gap-5 bg-slate-900/40 p-6 rounded-2xl border border-white/5 backdrop-blur-xl shadow-2xl">
        <div className="p-4 bg-gradient-to-br from-yellow-500 to-amber-600 rounded-2xl shadow-[0_0_20px_rgba(234,179,8,0.4)]">
          <Lightbulb size={32} className="text-white" />
        </div>
        <div>
          <h1 className="text-3xl font-black text-transparent bg-clip-text bg-gradient-to-r from-white to-slate-400">Strategic Recommendations</h1>
          <p className="text-yellow-200/80 mt-1 font-medium">AI-driven actionable strategies prioritized by business impact</p>
        </div>
      </div>
      
      <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
        <div className="bg-slate-900/60 border border-emerald-500/20 relative overflow-hidden p-8 rounded-2xl shadow-2xl backdrop-blur-xl transition-all duration-300 hover:shadow-[0_10px_30px_rgba(16,185,129,0.15)] group">
          <div className="absolute top-0 left-0 w-full h-1 bg-gradient-to-r from-emerald-400 to-teal-500"></div>
          <div className="flex justify-between items-start mb-4">
            <h2 className="text-sm font-bold text-emerald-400 uppercase tracking-widest flex items-center gap-2">
              <TrendingUp size={16} /> Estimated Revenue Impact
            </h2>
            <div className="p-2 bg-emerald-500/10 rounded-lg text-emerald-400 opacity-50 group-hover:opacity-100 transition-opacity">
              <DollarSign size={20} />
            </div>
          </div>
          <p className="text-5xl font-black text-transparent bg-clip-text bg-gradient-to-r from-emerald-400 to-teal-200">
            ${data.summary.total_estimated_revenue_increase.toLocaleString(undefined, {maximumFractionDigits:0})}
          </p>
          <p className="text-emerald-500/60 text-sm mt-4 font-medium flex items-center gap-1">
            <CheckCircle size={14} /> Based on successful execution of High Priority items
          </p>
        </div>

        <div className="bg-slate-900/60 border border-sky-500/20 relative overflow-hidden p-8 rounded-2xl shadow-2xl backdrop-blur-xl transition-all duration-300 hover:shadow-[0_10px_30px_rgba(14,165,233,0.15)] group">
          <div className="absolute top-0 left-0 w-full h-1 bg-gradient-to-r from-sky-400 to-blue-500"></div>
          <div className="flex justify-between items-start mb-4">
            <h2 className="text-sm font-bold text-sky-400 uppercase tracking-widest flex items-center gap-2">
              <Target size={16} /> Estimated Cost Savings
            </h2>
            <div className="p-2 bg-sky-500/10 rounded-lg text-sky-400 opacity-50 group-hover:opacity-100 transition-opacity">
              <DollarSign size={20} />
            </div>
          </div>
          <p className="text-5xl font-black text-transparent bg-clip-text bg-gradient-to-r from-sky-400 to-blue-200">
            ${data.summary.total_estimated_cost_savings.toLocaleString(undefined, {maximumFractionDigits:0})}
          </p>
          <p className="text-sky-500/60 text-sm mt-4 font-medium flex items-center gap-1">
            <CheckCircle size={14} /> Optimization of operational inefficiencies
          </p>
        </div>
      </div>

      <div className="grid grid-cols-1 xl:grid-cols-2 gap-6">
        <div className="bg-slate-900/60 border border-white/5 p-6 rounded-2xl shadow-2xl backdrop-blur-xl hover:border-white/10 transition-colors">
          <h3 className="text-lg font-bold text-white mb-2 ml-2">Impact vs. Confidence Matrix</h3>
          <div className="h-[400px] w-full">
            <Plot 
              data={impactMatrix.data} 
              layout={getChartLayout(impactMatrix.layout)} 
              useResizeHandler={true} 
              style={{width: '100%', height: '100%'}} 
              config={{displayModeBar: false}}
            />
          </div>
        </div>
        <div className="bg-slate-900/60 border border-white/5 p-6 rounded-2xl shadow-2xl backdrop-blur-xl hover:border-white/10 transition-colors">
          <h3 className="text-lg font-bold text-white mb-2 ml-2">Recommendation Priority Heatmap</h3>
          <div className="h-[400px] w-full">
            <Plot 
              data={priorityHeatmap.data} 
              layout={getChartLayout(priorityHeatmap.layout)} 
              useResizeHandler={true} 
              style={{width: '100%', height: '100%'}} 
              config={{displayModeBar: false}}
            />
          </div>
        </div>
      </div>

      <div className="mt-4">
        <div className="flex items-center gap-3 mb-6">
          <h2 className="text-2xl font-black text-white">Execution Plan</h2>
          <div className="h-px bg-gradient-to-r from-white/20 to-transparent flex-1"></div>
        </div>
        
        <div className="grid grid-cols-1 lg:grid-cols-2 xl:grid-cols-3 gap-6">
          {data.all_recommendations.map((rec, idx) => (
            <div key={idx} className="bg-slate-900/60 p-6 rounded-2xl border border-white/5 transition-all duration-300 hover:border-indigo-500/30 hover:bg-slate-800/80 hover:-translate-y-1 shadow-xl group flex flex-col h-full backdrop-blur-sm">
              <div className="flex justify-between items-start mb-4 gap-4">
                <span className={`px-3 py-1 rounded-full text-xs font-bold uppercase tracking-wider border whitespace-nowrap ${
                  rec.priority === 'Urgent' ? 'bg-rose-500/10 border-rose-500/20 text-rose-400' : 
                  rec.priority === 'High Priority' ? 'bg-amber-500/10 border-amber-500/20 text-amber-400' : 
                  'bg-sky-500/10 border-sky-500/20 text-sky-400'
                }`}>
                  {rec.priority}
                </span>
                <span className="text-xs font-bold text-slate-500 bg-slate-800 px-2 py-1 rounded border border-white/5">
                  {rec.category}
                </span>
              </div>
              
              <h3 className="text-xl font-bold text-white mb-3 leading-snug group-hover:text-indigo-300 transition-colors">{rec.title}</h3>
              <p className="text-slate-400 text-sm leading-relaxed mb-6 flex-1">{rec.description}</p>
              
              <div className="pt-4 border-t border-white/5 mt-auto">
                <div className="flex items-center justify-between text-sm">
                  <div className="flex flex-col">
                    <span className="text-slate-500 font-semibold text-xs uppercase mb-1">Confidence</span>
                    <span className="text-white font-mono font-medium">{(rec.impact.confidence_score * 100).toFixed(1)}%</span>
                  </div>
                  
                  <button className="flex items-center gap-1 text-indigo-400 hover:text-indigo-300 font-semibold text-sm transition-colors opacity-0 group-hover:opacity-100 -translate-x-2 group-hover:translate-x-0 transform duration-300">
                    Apply <ArrowRight size={16} />
                  </button>
                </div>
              </div>
            </div>
          ))}
        </div>
      </div>
    </div>
  );
}
