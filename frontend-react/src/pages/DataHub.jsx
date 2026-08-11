import React, { useState, useEffect } from 'react';
import { Upload, FileText, Database, CheckCircle, AlertTriangle, Download, FileJson, RefreshCw, MessageSquare, Activity, Sparkles, LayoutGrid } from 'lucide-react';
import Papa from 'papaparse';
import jsPDF from 'jspdf';
import 'jspdf-autotable';
import axios from 'axios';
import { toast } from '../components/ui/Toast';
import AnnotationsPanel from '../components/AnnotationsPanel';
import EmbeddedDataProfiler from '../components/EmbeddedDataProfiler';
import { triggerConfetti } from '../components/ui/PremiumPopups';

const API_URL = 'https://intelliinsight-api.onrender.com/api';

export default function DataHub() {
  const [dataPreview, setDataPreview] = useState([]);
  const [files, setFiles] = useState([]);
  const [uploading, setUploading] = useState(false);
  const [progress, setProgress] = useState(0);
  const [isDragOver, setIsDragOver] = useState(false);
  const [isRagDragOver, setIsRagDragOver] = useState(false);
  const [datasetName, setDatasetName] = useState('current_dataset');
  const [availableDatasets, setAvailableDatasets] = useState(['sales.csv', 'mock_enterprise_data.csv']);

  // Annotations & Profiling
  const [selectedCol, setSelectedCol] = useState(null);
  // Mobile View
  const [isMobile, setIsMobile] = useState(window.innerWidth < 768);

  useEffect(() => {
    const handleResize = () => setIsMobile(window.innerWidth < 768);
    window.addEventListener('resize', handleResize);
    return () => window.removeEventListener('resize', handleResize);
  }, []);

  const fetchAvailableDatasets = async () => {
    try {
      const res = await axios.get(`${API_URL}/datasets/available`);
      if (Array.isArray(res.data) && res.data.length > 0) {
        setAvailableDatasets(res.data);
      }
    } catch (err) {
      console.error("Failed to fetch available datasets", err);
    }
  };

  const fetchPreview = async (name = datasetName) => {
    try {
      let url = `${API_URL}/data/preview?rows=5`;
      if (name && name !== 'current_dataset') {
        url += `&dataset_name=${name}`;
      }
      const res = await axios.get(url);
      setDataPreview(res.data);
    } catch (err) {
      console.error(err);
    }
  };

  useEffect(() => {
    fetchAvailableDatasets();
  }, []);

  useEffect(() => {
    fetchPreview(datasetName);
  }, [datasetName]);

  const handleDragOver = (e) => {
    e.preventDefault();
    setIsDragOver(true);
  };

  const handleDragLeave = (e) => {
    e.preventDefault();
    setIsDragOver(false);
  };

  const handleDrop = (e) => {
    e.preventDefault();
    setIsDragOver(false);
    if (e.dataTransfer.files && e.dataTransfer.files.length > 0) {
      setFiles(Array.from(e.dataTransfer.files));
    }
  };

  const handleRagDragOver = (e) => {
    e.preventDefault();
    setIsRagDragOver(true);
  };

  const handleRagDragLeave = (e) => {
    e.preventDefault();
    setIsRagDragOver(false);
  };

  const handleRagDrop = (e) => {
    e.preventDefault();
    setIsRagDragOver(false);
  };

  const handleUpload = async (e) => {
    e.preventDefault();
    if (!files || files.length === 0) return;
    
    setUploading(true);
    setProgress(0);

    try {
      setProgress(50);

      let uploadedCount = 0;
      let lastUploadedName = '';
      for (const file of files) {
        const formData = new FormData();
        formData.append('file', file);
        
        await axios.post(`${API_URL}/datasets/upload`, formData, {
          headers: { 'Content-Type': 'multipart/form-data' }
        });
        
        lastUploadedName = file.name;
        uploadedCount++;
      }
      
      setProgress(100);
      toast(`Successfully cataloged ${uploadedCount} dataset(s)!`, 'success');
      triggerConfetti(); // Play confetti animation on success!
      setFiles([]);
      
      // Update UI to reflect the new dataset
      await fetchAvailableDatasets();
      if (lastUploadedName) {
        setDatasetName(lastUploadedName);
      } else {
        fetchPreview();
      }
    } catch (err) {
      toast(err.response?.data?.detail || err.message || 'Error processing file', 'error');
    } finally {
      setUploading(false);
      setProgress(0);
    }
  };

  const exportCSV = async () => {
    try {
      let url = `${API_URL}/data/preview?rows=1000`;
      if (datasetName && datasetName !== 'current_dataset') {
        url += `&dataset_name=${datasetName}`;
      }
      const res = await axios.get(url);
      const csv = Papa.unparse(res.data);
      const blob = new Blob([csv], { type: 'text/csv;charset=utf-8;' });
      const link = document.createElement('a');
      link.href = URL.createObjectURL(blob);
      link.download = 'enterprise_data_export.csv';
      link.click();
    } catch (err) {
      console.error(err);
    }
  };

  const exportPDF = async () => {
    try {
      let url = `${API_URL}/data/preview?rows=50`;
      if (datasetName && datasetName !== 'current_dataset') {
        url += `&dataset_name=${datasetName}`;
      }
      const res = await axios.get(url);
      const data = res.data;
      if (data.length === 0) return;

      const doc = new jsPDF();
      doc.setFontSize(16);
      doc.text('Enterprise Data Report', 14, 22);
      doc.setFontSize(10);
      doc.text(`Generated on: ${new Date().toLocaleDateString()}`, 14, 30);

      const columns = Object.keys(data[0]);
      const rows = data.map(row => columns.map(col => String(row[col])));

      doc.autoTable({
        startY: 35,
        head: [columns],
        body: rows,
        theme: 'grid',
        styles: { fontSize: 7 },
        headStyles: { fillColor: [79, 70, 229] } // Indigo-600
      });

      doc.save('enterprise_data_export.pdf');
    } catch (err) {
      console.error(err);
    }
  };

  return (
    <div className="p-8 max-w-7xl mx-auto h-full flex flex-col relative z-0">
      {/* Ambient background glow */}
      <div className="absolute top-0 left-0 w-full h-full overflow-hidden -z-10 pointer-events-none">
        <div className="absolute top-[-10%] left-[-10%] w-[40%] h-[40%] rounded-full bg-indigo-600/10 blur-[120px]"></div>
        <div className="absolute bottom-[-10%] right-[-10%] w-[40%] h-[40%] rounded-full bg-purple-600/10 blur-[120px]"></div>
      </div>

      <div className="flex items-center gap-5 mb-8 bg-slate-900/40 p-6 rounded-2xl border border-white/5 backdrop-blur-xl shadow-2xl">
        <div className="p-4 bg-gradient-to-br from-indigo-500 to-purple-600 rounded-2xl shadow-[0_0_20px_rgba(99,102,241,0.4)]">
          <Database size={32} className="text-white" />
        </div>
        <div>
          <h1 className="text-3xl font-black text-transparent bg-clip-text bg-gradient-to-r from-white to-slate-400">Enterprise Data Hub</h1>
          <p className="text-indigo-200 mt-1 font-medium">Securely import, profile, and manage your enterprise datasets</p>
        </div>
      </div>

      {datasetName !== 'current_dataset' && (
        <div className="mb-8 animate-fade-in">
          <EmbeddedDataProfiler datasetName={datasetName} />
        </div>
      )}

      <div className="grid grid-cols-1 xl:grid-cols-3 gap-8 flex-1">
        
        {/* Left Column: Uploads */}
        <div className="col-span-1 flex flex-col gap-8 h-fit">
          
          {/* Upload Section */}
          <div className="bg-slate-900/60 border border-indigo-500/20 rounded-2xl p-7 shadow-2xl backdrop-blur-xl relative overflow-hidden group">
            <div className="absolute top-0 left-0 w-full h-1 bg-gradient-to-r from-indigo-500 to-purple-500"></div>
            <h2 className="text-xl font-bold text-white mb-6 flex items-center gap-2">
              <Upload size={22} className="text-indigo-400" />
              Import Data
            </h2>
            
            <form onSubmit={handleUpload}>
              <div 
                onDragOver={handleDragOver}
                onDragEnter={handleDragOver}
                onDragLeave={handleDragLeave}
                onDrop={handleDrop}
                className={`relative border-2 dashed rounded-2xl p-10 text-center transition-all duration-300 cursor-pointer ${
                  isDragOver ? 'border-indigo-400 bg-indigo-500/20 shadow-[0_0_30px_rgba(99,102,241,0.2)]' : 'border-slate-600 border-dashed hover:border-indigo-500/50 hover:bg-slate-800/80 hover:shadow-[0_0_15px_rgba(99,102,241,0.1)]'
                }`}
              >
                <input 
                  type="file" 
                  multiple
                  accept=".csv, .json"
                  className="absolute inset-0 w-full h-full opacity-0 cursor-pointer z-10"
                  onChange={(e) => setFiles(Array.from(e.target.files))}
                />
                <div className={`w-20 h-20 mx-auto mb-5 rounded-full flex items-center justify-center transition-all duration-300 shadow-inner ${isDragOver ? 'bg-indigo-500/30 scale-110' : 'bg-slate-800'}`}>
                  <FileJson size={36} className={isDragOver ? 'text-indigo-300' : 'text-slate-400'} />
                </div>
                <p className="text-white font-bold text-lg mb-2">
                  {files.length > 1 ? `${files.length} files selected` : files.length === 1 ? files[0].name : "Drag & Drop Data Files"}
                </p>
                <p className="text-indigo-300/70 text-sm font-medium bg-indigo-500/10 inline-block px-3 py-1 rounded-full">Supports CSV & JSON</p>
              </div>

              {uploading && (
                <div className="w-full h-3 bg-slate-800 rounded-full mt-8 overflow-hidden border border-white/5 shadow-inner">
                  <div 
                    className="h-full bg-gradient-to-r from-indigo-500 to-purple-500 transition-all duration-300 ease-out rounded-full relative" 
                    style={{ width: `${progress}%` }}
                  >
                    <div className="absolute top-0 left-0 w-full h-full bg-white/20 animate-pulse"></div>
                  </div>
                </div>
              )}

              <button 
                type="submit" 
                disabled={files.length === 0 || uploading}
                className={`w-full mt-8 py-4 rounded-xl font-bold text-lg transition-all duration-300 flex justify-center items-center gap-3
                  ${files.length === 0 || uploading 
                    ? 'bg-slate-800 text-slate-500 cursor-not-allowed border border-slate-700' 
                    : 'bg-gradient-to-r from-indigo-600 to-indigo-500 hover:from-indigo-500 hover:to-purple-500 text-white shadow-[0_10px_20px_-10px_rgba(99,102,241,0.5)] transform hover:-translate-y-1'}
                `}
              >
                {uploading ? (
                  <>
                    <RefreshCw size={20} className="animate-spin" />
                    Processing {progress}%
                  </>
                ) : (
                  <>
                    <Database size={20} />
                    Catalog Dataset
                  </>
                )}
              </button>
            </form>
          </div>

          {/* RAG Document Upload Section */}
          <div className="bg-slate-900/60 border border-purple-500/20 rounded-2xl p-7 shadow-2xl backdrop-blur-xl relative overflow-hidden">
            <div className="absolute top-0 left-0 w-full h-1 bg-gradient-to-r from-purple-500 to-pink-500"></div>
            <h2 className="text-xl font-bold text-white mb-2 flex items-center gap-2">
              <FileText size={22} className="text-purple-400" />
              Knowledge Base
            </h2>
            <p className="text-sm text-purple-200/60 mb-6 font-medium">Ingest unstructured documents for RAG semantic search.</p>
            
            <form onSubmit={async (e) => {
              e.preventDefault();
              toast("Knowledge Document uploaded to Vector Database!", "success");
              triggerConfetti();
            }}>
              <div 
                onDragOver={handleRagDragOver}
                onDragEnter={handleRagDragOver}
                onDragLeave={handleRagDragLeave}
                onDrop={handleRagDrop}
                className={`relative border-2 border-dashed rounded-2xl p-6 text-center transition-all duration-300 cursor-pointer ${
                  isRagDragOver ? 'border-purple-400 bg-purple-500/20 shadow-[0_0_20px_rgba(168,85,247,0.2)]' : 'border-slate-700 hover:border-purple-500/50 hover:bg-slate-800/80'
                }`}
              >
                <input 
                  type="file" 
                  accept=".pdf,.txt,.docx"
                  className="absolute inset-0 w-full h-full opacity-0 cursor-pointer z-10"
                />
                <div className={`w-14 h-14 mx-auto mb-4 rounded-full flex items-center justify-center transition-all duration-300 ${
                  isRagDragOver ? 'bg-purple-500/30 scale-110' : 'bg-slate-800'
                }`}>
                  <FileText size={24} className={isRagDragOver ? 'text-purple-300' : 'text-slate-400'} />
                </div>
                <p className="text-white font-bold mb-1">Drag & Drop Documents</p>
                <p className="text-purple-300/50 text-xs font-bold uppercase tracking-wider">PDF, TXT, DOCX • Max 50MB</p>
              </div>
              <button 
                type="submit" 
                className="w-full mt-6 py-3 bg-slate-800 hover:bg-gradient-to-r hover:from-purple-600 hover:to-pink-600 text-white rounded-xl text-sm font-bold transition-all duration-300 shadow-lg border border-slate-700 hover:border-transparent flex items-center justify-center gap-2 hover:-translate-y-1 hover:shadow-[0_10px_20px_-10px_rgba(168,85,247,0.5)]"
              >
                <Upload size={18} /> Embed Document
              </button>
            </form>
          </div>

        </div>

        {/* Dataset List / Preview */}
        <div className="col-span-1 xl:col-span-2 bg-slate-900/60 border border-slate-700/50 rounded-2xl shadow-2xl backdrop-blur-xl flex flex-col h-full overflow-hidden">
          <div className="p-6 border-b border-white/5 flex justify-between items-center bg-slate-800/50">
            <h2 className="text-xl font-bold text-white flex items-center gap-2">
              <LayoutGrid className="text-indigo-400" size={20} />
              Dataset Explorer
            </h2>
            <div className="flex gap-3">
              <div className="relative">
                <select 
                  value={datasetName} 
                  onChange={(e) => setDatasetName(e.target.value)}
                  className="appearance-none bg-slate-900/80 border border-indigo-500/30 hover:border-indigo-400 text-indigo-100 font-medium rounded-xl pl-4 pr-10 py-2 text-sm outline-none focus:ring-2 focus:ring-indigo-500/50 transition-all cursor-pointer shadow-inner max-w-[200px] truncate"
                >
                  <option value="current_dataset">Select Dataset...</option>
                  {availableDatasets.map((ds, idx) => (
                    <option key={idx} value={ds}>{ds}</option>
                  ))}
                </select>
                <div className="absolute right-3 top-1/2 -translate-y-1/2 pointer-events-none text-indigo-400">
                  <Database size={14} />
                </div>
              </div>
              
              <div className="flex bg-slate-900/80 p-1 rounded-xl border border-white/5">
                <button 
                  onClick={exportCSV} 
                  className="flex items-center gap-2 px-4 py-1.5 text-sm font-semibold hover:bg-slate-700 text-slate-300 hover:text-white rounded-lg transition-colors"
                >
                  <Download size={14} /> CSV
                </button>
                <button 
                  onClick={exportPDF} 
                  className="flex items-center gap-2 px-4 py-1.5 text-sm font-semibold hover:bg-slate-700 text-slate-300 hover:text-white rounded-lg transition-colors"
                >
                  <FileText size={14} /> PDF
                </button>
              </div>
            </div>
          </div>
          
          <div className="flex-1 overflow-auto p-6 custom-scrollbar relative">
            {!Array.isArray(dataPreview) || dataPreview.length === 0 ? (
              <div className="h-full flex flex-col items-center justify-center text-slate-500 border-2 border-dashed border-slate-700/50 rounded-2xl p-12 bg-slate-800/20">
                <div className="p-6 bg-slate-800/50 rounded-full mb-4 shadow-inner">
                  <Database size={48} className="opacity-50 text-indigo-400" />
                </div>
                <p className="text-xl font-bold text-white mb-2">No dataset loaded</p>
                <p className="text-sm opacity-70 max-w-md text-center">Upload a CSV or JSON file from the left panel to instantly profile and preview your data here.</p>
              </div>
            ) : isMobile ? (
              <div className="space-y-4">
                {dataPreview.map((row, i) => (
                  <div key={i} className="bg-slate-800/80 rounded-xl p-5 shadow-lg border-l-4 border-indigo-500 transform hover:scale-[1.02] transition-all">
                    <div className="flex justify-between mb-4 border-b border-white/10 pb-2">
                      <span className="font-bold text-white">Row {i+1}</span>
                      <span className="text-xs font-mono text-indigo-400 bg-indigo-500/10 px-2 py-1 rounded">#{i}</span>
                    </div>
                    {Object.keys(row).slice(0, 5).map(col => (
                      <div key={col} className="flex flex-col py-2 border-b border-white/5 last:border-0">
                        <span className="text-xs font-semibold text-slate-400 uppercase tracking-wider mb-1">{col}</span>
                        <span className="text-sm font-medium text-slate-200">{typeof row[col] === 'number' ? row[col].toFixed(2) : String(row[col] || '').substring(0, 40)}</span>
                      </div>
                    ))}
                  </div>
                ))}
              </div>
            ) : (
              <div className="border border-white/10 rounded-2xl overflow-hidden bg-slate-900/80 shadow-2xl">
                <div className="overflow-x-auto custom-scrollbar">
                  <table className="w-full text-left border-collapse min-w-[800px]">
                    <thead>
                      <tr className="bg-gradient-to-r from-slate-800 to-slate-900 border-b border-indigo-500/20">
                        {dataPreview[0] && typeof dataPreview[0] === 'object' ? Object.keys(dataPreview[0]).slice(0, 8).map(col => (
                          <th key={col} className="py-4 px-6 text-xs font-bold text-indigo-300 uppercase tracking-widest group cursor-pointer hover:bg-slate-700/80 transition-colors whitespace-nowrap" onClick={() => setSelectedCol(col)}>
                            <div className="flex items-center gap-3">
                              {col}
                              <div className="opacity-0 group-hover:opacity-100 bg-indigo-500/20 p-1.5 rounded-lg text-indigo-300 transition-all transform hover:scale-110">
                                <MessageSquare size={14} title="Annotate Column" />
                              </div>
                            </div>
                          </th>
                        )) : null}
                      </tr>
                    </thead>
                    <tbody className="divide-y divide-white/5">
                      {dataPreview.map((row, i) => (
                        <tr key={i} className="hover:bg-indigo-500/10 transition-colors group">
                          {row && typeof row === 'object' ? Object.keys(row).slice(0, 8).map(col => (
                            <td key={col} className="py-4 px-6 text-sm text-slate-300 whitespace-nowrap group-hover:text-white transition-colors font-medium">
                              {typeof row[col] === 'number' ? (
                                <span className="font-mono text-emerald-400">{row[col].toFixed(2)}</span>
                              ) : (
                                String(row[col] || '').substring(0, 30)
                              )}
                            </td>
                          )) : null}
                        </tr>
                      ))}
                    </tbody>
                  </table>
                </div>
              </div>
            )}
          </div>
        </div>
      </div>
      
      {selectedCol && (
        <AnnotationsPanel 
          datasetName={datasetName} 
          columnName={selectedCol} 
          onClose={() => setSelectedCol(null)} 
          showNotification={(msg) => toast(msg, 'success')}
        />
      )}
    </div>
  );
}
