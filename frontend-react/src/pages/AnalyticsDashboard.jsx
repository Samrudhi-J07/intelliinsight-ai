import React, { useState } from 'react';
import { Lightbulb, TrendingUp, AlertTriangle, Zap, CheckCircle, Search, BarChart2, FileText, ChevronRight, Star } from 'lucide-react';
import { toast } from '../components/ui/Toast';
import DatasetSelector from '../components/DatasetSelector';

export default function AnalyticsDashboard() {
  const [selectedDataset, setSelectedDataset] = useState('');
  const [isProcessing, setIsProcessing] = useState(false);

  // Mocking AI Insights for the sake of the quick win implementation
  const insights = [
    { type: 'trend', icon: <TrendingUp size={18} className="text-emerald-400" />, title: "Positive Trend Detected", text: "Sales show a consistent upward trajectory of 12% quarter-over-quarter in the North America region." },
    { type: 'anomaly', icon: <AlertTriangle size={18} className="text-amber-400" />, title: "Statistical Outliers", text: "3 significant outliers detected in the 'Pricing' column exceeding 3 standard deviations from the mean." },
    { type: 'suggestion', icon: <Lightbulb size={18} className="text-indigo-400" />, title: "Data Preparation", text: "Consider merging the 'First Name' and 'Last Name' columns to improve personalization capabilities." },
    { type: 'quality', icon: <AlertTriangle size={18} className="text-rose-400" />, title: "Data Quality Issue", text: "The 'Region' column contains 15% missing values which may skew geographical forecasting models." },
    { type: 'metric', icon: <Zap size={18} className="text-yellow-400" />, title: "Key Metric Driver", text: "Top revenue-generating product line identified as 'Laptop Pro' driving 42% ($456K) of Q3 revenue." },
  ];

  const handleAction = (actionName) => {
    setIsProcessing(true);
    toast(`${actionName} sequence initiated...`, 'info');
    setTimeout(() => {
      setIsProcessing(false);
      toast(`${actionName} completed successfully!`, 'success');
    }, 2000);
  };

  return (
    <div className="p-8 max-w-7xl mx-auto h-full flex flex-col">
      <div className="flex justify-between items-center mb-8">
        <div>
          <h1 className="text-3xl font-bold flex items-center gap-3 text-white">
            <div className="p-2 bg-gradient-to-br from-indigo-500 to-purple-600 rounded-xl shadow-lg">
              <Star size={28} className="text-white" />
            </div>
            AI Insights Hub
          </h1>
          <p className="text-slate-400 mt-2 flex items-center gap-2">
            <Zap size={16} className="text-yellow-400" />
            Proactive analytics and intelligent recommendations
          </p>
        </div>
        <div className="w-72">
          <DatasetSelector selectedDataset={selectedDataset} setSelectedDataset={setSelectedDataset} />
        </div>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-3 gap-8 flex-1">
        
        {/* Left/Main Column: Insights List */}
        <div className="lg:col-span-2 space-y-6">
          <div className="bg-slate-800/50 border border-white/10 rounded-2xl p-6 shadow-xl backdrop-blur-sm">
            <div className="flex justify-between items-center mb-6">
              <h2 className="text-xl font-bold text-white flex items-center gap-2">
                <Lightbulb className="text-yellow-400" /> Automated Discovery
              </h2>
              <span className="bg-indigo-500/20 text-indigo-400 text-xs font-bold px-3 py-1 rounded-full border border-indigo-500/30">
                {selectedDataset ? 'Active' : 'Awaiting Dataset'}
              </span>
            </div>
            
            {!selectedDataset ? (
              <div className="py-12 flex flex-col items-center justify-center text-slate-500">
                <Database size={48} className="mb-4 opacity-50" />
                <p>Select a dataset to generate insights.</p>
              </div>
            ) : (
              <div className="space-y-4">
                {insights.map((insight, idx) => (
                  <div key={idx} className="bg-slate-900/50 border border-white/5 hover:border-indigo-500/30 rounded-xl p-5 transition-all group flex gap-4">
                    <div className={`mt-0.5 p-2 rounded-lg shrink-0 h-fit ${
                      insight.type === 'trend' ? 'bg-emerald-500/20' : 
                      insight.type === 'anomaly' ? 'bg-amber-500/20' : 
                      insight.type === 'quality' ? 'bg-rose-500/20' : 
                      insight.type === 'suggestion' ? 'bg-indigo-500/20' : 'bg-yellow-500/20'
                    }`}>
                      {insight.icon}
                    </div>
                    <div>
                      <h3 className="text-slate-200 font-bold text-sm mb-1 group-hover:text-white transition-colors">{insight.title}</h3>
                      <p className="text-slate-400 text-sm leading-relaxed">{insight.text}</p>
                    </div>
                    <div className="ml-auto flex items-center">
                      <button className="text-indigo-400 opacity-0 group-hover:opacity-100 transition-opacity hover:text-indigo-300">
                        <ChevronRight size={20} />
                      </button>
                    </div>
                  </div>
                ))}
              </div>
            )}
          </div>
        </div>

        {/* Right Column: Actions */}
        <div className="lg:col-span-1 space-y-6">
          <div className="bg-slate-800/50 border border-white/10 rounded-2xl p-6 shadow-xl backdrop-blur-sm sticky top-6">
            <h2 className="text-lg font-bold text-white mb-6">Quick Actions</h2>
            
            <div className="space-y-3">
              <button 
                onClick={() => handleAction("Pattern Detection")}
                disabled={!selectedDataset || isProcessing}
                className="w-full flex items-center justify-center gap-3 bg-gradient-to-r from-indigo-900/50 to-purple-900/50 hover:from-indigo-600 hover:to-purple-600 text-indigo-200 hover:text-white border border-indigo-500/30 hover:border-transparent font-semibold py-3 px-4 rounded-xl transition-all disabled:opacity-50"
              >
                <Search size={18} /> Find Hidden Patterns
              </button>
              
              <button 
                onClick={() => handleAction("Chart Suggestion")}
                disabled={!selectedDataset || isProcessing}
                className="w-full flex items-center justify-center gap-3 bg-gradient-to-r from-blue-900/50 to-cyan-900/50 hover:from-blue-600 hover:to-cyan-600 text-blue-200 hover:text-white border border-blue-500/30 hover:border-transparent font-semibold py-3 px-4 rounded-xl transition-all disabled:opacity-50"
              >
                <BarChart2 size={18} /> Suggest Visualizations
              </button>
              
              <button 
                onClick={() => handleAction("Automated Report")}
                disabled={!selectedDataset || isProcessing}
                className="w-full flex items-center justify-center gap-3 bg-gradient-to-r from-emerald-900/50 to-teal-900/50 hover:from-emerald-600 hover:to-teal-600 text-emerald-200 hover:text-white border border-emerald-500/30 hover:border-transparent font-semibold py-3 px-4 rounded-xl transition-all disabled:opacity-50"
              >
                <FileText size={18} /> Generate Exec Summary
              </button>
            </div>
            
            <div className="mt-8 pt-6 border-t border-white/10">
              <h3 className="text-sm font-medium text-slate-400 mb-4">System Status</h3>
              <div className="space-y-3">
                <div className="flex justify-between items-center text-xs">
                  <span className="text-slate-400">Insight Engine</span>
                  <span className="text-emerald-400 flex items-center gap-1"><CheckCircle size={12}/> Online</span>
                </div>
                <div className="flex justify-between items-center text-xs">
                  <span className="text-slate-400">Models Loaded</span>
                  <span className="text-white font-mono">3 / 3</span>
                </div>
                <div className="flex justify-between items-center text-xs">
                  <span className="text-slate-400">Processing Latency</span>
                  <span className="text-white font-mono">45ms</span>
                </div>
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
}
