import React, { useState, useRef, useEffect } from 'react';
import { FileText, Download, FileSpreadsheet, Calendar, Clock, X, CheckCircle, Bot, Zap, Send, Loader2, Database, BrainCircuit, PenTool, LayoutDashboard, ChevronRight } from 'lucide-react';
import DatasetSelector from '../components/DatasetSelector';
import ReactMarkdown from 'react-markdown';
import Plot from 'react-plotly.js';

export default function ReportsDashboard() {
  const [selectedDataset, setSelectedDataset] = useState('');
  const [prompt, setPrompt] = useState('Analyze the recent trends in our sales data and generate a comprehensive executive report.');
  const [reportType, setReportType] = useState('Executive Summary');
  const [formatType, setFormatType] = useState('PDF');
  
  const [isGenerating, setIsGenerating] = useState(false);
  const [error, setError] = useState('');
  
  const [reportResult, setReportResult] = useState(null);
  
  // Schedule Modal
  const [showScheduleModal, setShowScheduleModal] = useState(false);
  const [scheduleSuccess, setScheduleSuccess] = useState(false);
  const [scheduleConfig, setScheduleConfig] = useState({ frequency: 'weekly', email: '' });
  const [isScheduling, setIsScheduling] = useState(false);
  const [scheduleError, setScheduleError] = useState('');

  const reportContainerRef = useRef(null);

  const handleGenerate = async () => {
    if (!prompt.trim()) return;
    
    setIsGenerating(true);
    setError('');
    setReportResult(null);
    
    try {
      const res = await fetch(`https://intelliinsight-api.onrender.com/api/reports/multi-agent`, {
        method: 'POST',
        headers: { 
          'Content-Type': 'application/json',
          'Authorization': `Bearer ${localStorage.getItem('token')}` 
        },
        body: JSON.stringify({
          query: `[Format: ${formatType}] [Type: ${reportType}] ${prompt}`,
          dataset: selectedDataset
        })
      });
      
      if (!res.ok) {
        const errorData = await res.json();
        throw new Error(errorData.detail || "Failed to generate report");
      }
      
      const data = await res.json();
      setReportResult(data);
      
      // Scroll to report
      setTimeout(() => {
        reportContainerRef.current?.scrollIntoView({ behavior: 'smooth' });
      }, 500);
      
    } catch (err) {
      setError(err.message);
    } finally {
      setIsGenerating(false);
    }
  };

  const handleDownload = async (format) => {
    if (!selectedDataset) return;
    
    setIsGenerating(true);
    setError('');
    
    try {
      const res = await fetch(`https://intelliinsight-api.onrender.com/api/reports/generate?dataset=${encodeURIComponent(selectedDataset)}&format=${format}`, {
        method: 'POST',
        headers: { 'Authorization': `Bearer ${localStorage.getItem('token')}` }
      });
      
      if (!res.ok) {
        const errorData = await res.json();
        throw new Error(errorData.detail || "Failed to generate report");
      }
      
      // Handle file download
      const blob = await res.blob();
      const url = window.URL.createObjectURL(blob);
      const a = document.createElement('a');
      a.href = url;
      a.download = `report_${selectedDataset || 'dataset'}.${format === 'excel' ? 'xlsx' : 'pdf'}`;
      document.body.appendChild(a);
      a.click();
      window.URL.revokeObjectURL(url);
      a.remove();
      
    } catch (err) {
      setError(err.message);
    } finally {
      setIsGenerating(false);
    }
  };

  const handleSaveSchedule = async () => {
    if (!scheduleConfig.email) return;
    setIsScheduling(true);
    setScheduleError('');
    
    try {
      const res = await fetch('https://intelliinsight-api.onrender.com/api/reports/schedule', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
          'Authorization': `Bearer ${localStorage.getItem('token')}`
        },
        body: JSON.stringify({
          dataset: selectedDataset,
          frequency: scheduleConfig.frequency,
          email: scheduleConfig.email
        })
      });
      
      const data = await res.json();
      if (!res.ok) {
        throw new Error(data.detail || "Failed to schedule report");
      }
      
      setScheduleSuccess(true);
      setTimeout(() => {
        setShowScheduleModal(false);
        setScheduleSuccess(false);
      }, 3000);
      
    } catch (err) {
      setScheduleError(err.message);
    } finally {
      setIsScheduling(false);
    }
  };

  return (
    <div className="p-8 max-w-7xl mx-auto">
      <div className="flex justify-between items-center mb-8">
        <div>
          <h1 className="text-3xl font-bold flex items-center gap-3 text-white">
            <div className="p-2 bg-gradient-to-br from-indigo-500 to-purple-600 rounded-xl shadow-lg">
              <FileText size={28} className="text-white" />
            </div>
            Intelligent Reports
          </h1>
          <p className="text-slate-400 mt-2 flex items-center gap-2">
            <Zap size={16} className="text-yellow-400" />
            Powered by Groq Multi-Agent Orchestration
          </p>
        </div>
        <div className="w-72">
          <DatasetSelector selectedDataset={selectedDataset} setSelectedDataset={setSelectedDataset} />
        </div>
      </div>
      
      {error && <div className="bg-red-900/50 border border-red-500 text-red-300 p-4 rounded-xl mb-6 flex items-center gap-3"><X size={20} /> {error}</div>}

      <div className="grid grid-cols-1 lg:grid-cols-3 gap-8 mb-8">
        {/* Left Column: Input and Actions */}
        <div className="lg:col-span-1 space-y-6">
          <div className="bg-slate-800/50 border border-white/10 rounded-2xl p-6 shadow-xl backdrop-blur-sm relative overflow-hidden">
            <div className="absolute top-0 right-0 w-32 h-32 bg-indigo-500/10 rounded-full blur-3xl"></div>
            <h2 className="text-xl font-bold text-white mb-4 flex items-center gap-2">
              <Bot className="text-indigo-400" /> Report Instructions
            </h2>
            
            <div className="grid grid-cols-2 gap-4 mb-4">
              <div>
                <label className="block text-xs font-semibold text-slate-400 mb-1">Report Type</label>
                <select 
                  value={reportType} 
                  onChange={e => setReportType(e.target.value)}
                  className="w-full bg-slate-900 border border-slate-700 rounded-lg p-2.5 text-white focus:border-indigo-500 outline-none text-sm"
                >
                  <option>Executive Summary</option>
                  <option>Detailed Analysis</option>
                  <option>Performance Review</option>
                  <option>Forecast Report</option>
                </select>
              </div>
              <div>
                <label className="block text-xs font-semibold text-slate-400 mb-1">Format</label>
                <select 
                  value={formatType} 
                  onChange={e => setFormatType(e.target.value)}
                  className="w-full bg-slate-900 border border-slate-700 rounded-lg p-2.5 text-white focus:border-indigo-500 outline-none text-sm"
                >
                  <option>PDF</option>
                  <option>HTML</option>
                  <option>Excel</option>
                  <option>PowerPoint</option>
                </select>
              </div>
            </div>

            <textarea
              value={prompt}
              onChange={(e) => setPrompt(e.target.value)}
              placeholder="What kind of report do you need? e.g. Analyze recent trends and generate a summary..."
              className="w-full bg-slate-900/80 border border-slate-700 rounded-xl p-4 text-white focus:border-indigo-500 focus:ring-1 focus:ring-indigo-500 outline-none resize-none h-24 mb-4 text-sm"
            />
            
            <button
              onClick={handleGenerate}
              disabled={isGenerating || !prompt.trim()}
              className="w-full py-3 bg-gradient-to-r from-indigo-600 to-purple-600 hover:from-indigo-500 hover:to-purple-500 text-white rounded-xl font-bold shadow-[0_0_20px_rgba(124,77,255,0.3)] transition-all transform hover:scale-[1.02] disabled:opacity-50 disabled:hover:scale-100 flex items-center justify-center gap-2"
            >
              {isGenerating ? (
                <><Loader2 className="animate-spin" size={20} /> Generating...</>
              ) : (
                <><BrainCircuit size={20} /> Generate AI Report</>
              )}
            </button>
          </div>
          
          <div className="bg-slate-800/50 border border-white/10 rounded-2xl p-6 shadow-xl backdrop-blur-sm">
            <h2 className="text-lg font-bold text-white mb-4 flex items-center gap-2">
              <LayoutDashboard className="text-indigo-400" /> Legacy Exports
            </h2>
            <div className="space-y-3">
              <button 
                onClick={() => handleDownload('pdf')}
                disabled={isGenerating || !selectedDataset}
                className="w-full flex items-center justify-center gap-2 bg-slate-900/80 hover:bg-slate-700 text-slate-300 border border-slate-700 hover:border-slate-500 font-semibold py-2.5 px-4 rounded-xl transition-all disabled:opacity-50"
              >
                <FileText size={18} className="text-red-400" /> Download Static PDF
              </button>
              
              <button 
                onClick={() => handleDownload('excel')}
                disabled={isGenerating || !selectedDataset}
                className="w-full flex items-center justify-center gap-2 bg-slate-900/80 hover:bg-slate-700 text-slate-300 border border-slate-700 hover:border-slate-500 font-semibold py-2.5 px-4 rounded-xl transition-all disabled:opacity-50"
              >
                <FileSpreadsheet size={18} className="text-green-400" /> Download Static Excel
              </button>
              
              <div className="my-4 border-t border-white/10"></div>
              
              <button 
                onClick={() => setShowScheduleModal(true)}
                disabled={!selectedDataset}
                className="w-full flex items-center justify-center gap-2 bg-indigo-900/30 hover:bg-indigo-900/50 text-indigo-300 border border-indigo-500/30 font-semibold py-2.5 px-4 rounded-xl transition-all disabled:opacity-50"
              >
                <Calendar size={18} /> Schedule Automated Reports
              </button>
            </div>
          </div>
        </div>

        {/* Right Column: Orchestration Pipeline and Result */}
        <div className="lg:col-span-2 space-y-6">
          {/* Orchestration Pipeline Visualization */}
          <div className="bg-slate-800/50 border border-white/10 rounded-2xl p-6 shadow-xl backdrop-blur-sm">
            <h2 className="text-lg font-bold text-white mb-6 flex items-center gap-2">
              <Zap className="text-yellow-400" /> Multi-Agent Workflow
            </h2>
            
            <div className="flex flex-col md:flex-row items-center justify-between gap-4">
              {/* Agent 1 */}
              <div className={`flex flex-col items-center gap-2 flex-1 w-full p-4 rounded-xl border transition-all duration-500 ${isGenerating || reportResult ? 'bg-indigo-900/40 border-indigo-500/50' : 'bg-slate-900/50 border-white/5'}`}>
                <div className={`w-12 h-12 rounded-full flex items-center justify-center shadow-lg ${isGenerating || reportResult ? 'bg-indigo-500 text-white shadow-indigo-500/50' : 'bg-slate-800 text-slate-500'}`}>
                  <BrainCircuit size={24} />
                </div>
                <span className="font-semibold text-sm text-center text-slate-300">Planner Agent</span>
                <span className="text-[10px] text-center text-slate-500">Formulates strategy</span>
              </div>
              
              <ChevronRight className="hidden md:block text-slate-600 shrink-0" />
              
              {/* Agent 2 */}
              <div className={`flex flex-col items-center gap-2 flex-1 w-full p-4 rounded-xl border transition-all duration-500 delay-150 ${reportResult ? 'bg-indigo-900/40 border-indigo-500/50' : 'bg-slate-900/50 border-white/5'}`}>
                <div className={`w-12 h-12 rounded-full flex items-center justify-center shadow-lg ${reportResult ? 'bg-purple-500 text-white shadow-purple-500/50' : 'bg-slate-800 text-slate-500'}`}>
                  <Database size={24} />
                </div>
                <span className="font-semibold text-sm text-center text-slate-300">Data Agent</span>
                <span className="text-[10px] text-center text-slate-500">Executes Pandas logic</span>
              </div>
              
              <ChevronRight className="hidden md:block text-slate-600 shrink-0" />
              
              {/* Agent 3 */}
              <div className={`flex flex-col items-center gap-2 flex-1 w-full p-4 rounded-xl border transition-all duration-500 delay-300 ${reportResult ? 'bg-indigo-900/40 border-indigo-500/50' : 'bg-slate-900/50 border-white/5'}`}>
                <div className={`w-12 h-12 rounded-full flex items-center justify-center shadow-lg ${reportResult ? 'bg-blue-500 text-white shadow-blue-500/50' : 'bg-slate-800 text-slate-500'}`}>
                  <PenTool size={24} />
                </div>
                <span className="font-semibold text-sm text-center text-slate-300">Writer Agent</span>
                <span className="text-[10px] text-center text-slate-500">Synthesizes markdown</span>
              </div>
            </div>
            
            {/* Agent Thoughts Stream */}
            {(isGenerating || reportResult) && (
              <div className="mt-6 bg-black/40 rounded-xl p-4 border border-white/5 font-mono text-xs max-h-40 overflow-y-auto custom-scrollbar">
                {reportResult?.agent_thoughts ? (
                  reportResult.agent_thoughts.map((t, idx) => (
                    <div key={idx} className="mb-2 last:mb-0 animate-fade-in">
                      <span className="text-indigo-400 font-bold">[{t.agent}]</span>{' '}
                      <span className="text-slate-300">{t.action}</span>
                      {t.details && <div className="text-slate-500 mt-0.5 ml-4 text-[10px]">{t.details}</div>}
                    </div>
                  ))
                ) : (
                  <div className="flex items-center gap-2 text-indigo-400 animate-pulse">
                    <Loader2 size={12} className="animate-spin" /> Orchestrating workflow across agents...
                  </div>
                )}
              </div>
            )}
          </div>

          {/* Generated Report Output */}
          <div ref={reportContainerRef} className={`transition-all duration-500 ${reportResult ? 'opacity-100 translate-y-0' : 'opacity-0 translate-y-4 hidden'}`}>
            {reportResult && (
              <div className="bg-slate-800/80 border border-white/10 rounded-2xl p-8 shadow-2xl backdrop-blur-xl relative">
                <div className="absolute top-4 right-4 flex gap-2">
                  <button className="px-3 py-1.5 bg-white/10 hover:bg-white/20 rounded-lg text-xs font-semibold text-white transition-colors flex items-center gap-1">
                    <Download size={14} /> Export
                  </button>
                </div>
                
                {reportResult.chart_json && (
                  <div className="mb-8 p-4 bg-white/5 rounded-xl border border-white/10">
                    <Plot
                      data={reportResult.chart_json.data}
                      layout={{
                        ...reportResult.chart_json.layout, 
                        autosize: true,
                        margin: {l:40, r:20, t:40, b:40},
                        paper_bgcolor: 'transparent',
                        plot_bgcolor: 'transparent',
                        font: { color: '#e2e8f0' }
                      }}
                      useResizeHandler={true}
                      style={{width: "100%", height: "350px"}}
                      config={{displayModeBar: false, responsive: true}}
                    />
                  </div>
                )}
                
                <div className="prose prose-invert prose-indigo max-w-none">
                  {reportResult.report_markdown ? (
                    <ReactMarkdown>{reportResult.report_markdown}</ReactMarkdown>
                  ) : (
                    <div className="text-slate-400 italic">No textual report was generated.</div>
                  )}
                </div>
              </div>
            )}
          </div>
        </div>
      </div>

      {/* Schedule Modal */}
      {showScheduleModal && (
        <div className="fixed inset-0 bg-black/80 backdrop-blur-sm flex items-center justify-center z-50 animate-fade-in">
          <div className="bg-slate-800 border border-slate-700 rounded-2xl p-8 max-w-md w-full shadow-2xl relative scale-100 animate-scale-in">
            <button onClick={() => setShowScheduleModal(false)} className="absolute top-4 right-4 text-slate-400 hover:text-white transition-colors">
              <X size={20} />
            </button>
            <h3 className="text-2xl font-bold mb-2 flex items-center gap-2 text-white">
              <Clock className="text-indigo-400" /> Schedule Delivery
            </h3>
            <p className="text-slate-400 text-sm mb-6">Automate your reporting workflow.</p>
            
            {scheduleSuccess ? (
              <div className="py-8 text-center text-green-400 flex flex-col items-center">
                <CheckCircle size={56} className="mb-4 text-green-500 drop-shadow-[0_0_15px_rgba(34,197,94,0.5)]" />
                <p className="font-bold text-xl text-white">Scheduled Successfully!</p>
                <p className="text-sm text-green-200 mt-2">Reports will be sent to <span className="font-semibold text-white">{scheduleConfig.email}</span></p>
              </div>
            ) : (
              <div className="space-y-5">
                <div>
                  <label className="block text-sm font-medium text-slate-300 mb-1.5">Selected Dataset</label>
                  <input type="text" value={selectedDataset || 'No dataset selected'} disabled className="w-full bg-slate-900/50 border border-slate-700 rounded-xl p-3 text-slate-500 cursor-not-allowed" />
                </div>
                <div>
                  <label className="block text-sm font-medium text-slate-300 mb-1.5">Delivery Frequency</label>
                  <select 
                    value={scheduleConfig.frequency} 
                    onChange={e => setScheduleConfig({...scheduleConfig, frequency: e.target.value})}
                    className="w-full bg-slate-900 border border-slate-700 rounded-xl p-3 text-white focus:border-indigo-500 focus:ring-1 focus:ring-indigo-500 outline-none transition-all"
                  >
                    <option value="daily">Daily</option>
                    <option value="weekly">Weekly</option>
                    <option value="monthly">Monthly</option>
                  </select>
                </div>
                <div>
                  <label className="block text-sm font-medium text-slate-300 mb-1.5">Recipient Email</label>
                  <input 
                    type="email" 
                    placeholder="manager@enterprise.com"
                    value={scheduleConfig.email}
                    onChange={e => setScheduleConfig({...scheduleConfig, email: e.target.value})}
                    className="w-full bg-slate-900 border border-slate-700 rounded-xl p-3 text-white focus:border-indigo-500 focus:ring-1 focus:ring-indigo-500 outline-none transition-all" 
                  />
                </div>

                {scheduleError && (
                  <div className="bg-red-900/30 border border-red-500/50 text-red-300 p-3 rounded-xl text-sm flex items-start gap-2">
                    <X size={16} className="mt-0.5 shrink-0" />
                    {scheduleError}
                  </div>
                )}

                <button 
                  onClick={handleSaveSchedule}
                  disabled={!scheduleConfig.email || isScheduling}
                  className="w-full mt-2 bg-gradient-to-r from-indigo-600 to-purple-600 hover:from-indigo-500 hover:to-purple-500 disabled:opacity-50 disabled:cursor-not-allowed text-white font-bold py-3 px-4 rounded-xl shadow-lg transition-all flex justify-center items-center gap-2"
                >
                  {isScheduling ? <><Loader2 className="animate-spin" size={18} /> Scheduling...</> : 'Save Schedule'}
                </button>
              </div>
            )}
          </div>
        </div>
      )}
      
      <style dangerouslySetInnerHTML={{__html: `
        @keyframes scaleIn {
          from { transform: scale(0.95); opacity: 0; }
          to { transform: scale(1); opacity: 1; }
        }
        .animate-scale-in {
          animation: scaleIn 0.3s cubic-bezier(0.16, 1, 0.3, 1) forwards;
        }
      `}} />
    </div>
  );
}
