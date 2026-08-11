import React, { useState, useEffect } from 'react';
import axios from 'axios';
import { FileText, RefreshCw, GitCommit, Database, ShieldCheck, HardDrive, Search } from 'lucide-react';

const API_URL = 'https://intelliinsight-api.onrender.com/api';

const UploadHistory = () => {
  const [datasets, setDatasets] = useState([]);
  const [loading, setLoading] = useState(true);
  const [searchQuery, setSearchQuery] = useState('');

  useEffect(() => {
    fetchDatasets();
  }, []);

  const fetchDatasets = async () => {
    setLoading(true);
    try {
      const res = await axios.get(`${API_URL}/datasets`);
      setDatasets(res.data.datasets.sort((a, b) => b.id - a.id));
    } catch (e) {
      console.error(e);
    } finally {
      setLoading(false);
    }
  };

  const formatBytes = (bytes) => {
    if (!bytes) return 'Unknown Size';
    if (bytes === 0) return '0 Bytes';
    const k = 1024;
    const sizes = ['Bytes', 'KB', 'MB', 'GB', 'TB'];
    const i = Math.floor(Math.log(bytes) / Math.log(k));
    return parseFloat((bytes / Math.pow(k, i)).toFixed(2)) + ' ' + sizes[i];
  };

  const filteredDatasets = datasets.filter(d => 
    (d.original_filename || d.name || '').toLowerCase().includes(searchQuery.toLowerCase())
  );

  return (
    <div className="p-6 h-full flex flex-col gap-6">
      <div className="flex flex-wrap justify-between items-center gap-4">
        <div>
          <h1 className="text-3xl font-bold text-white flex items-center gap-3">
            <FileText size={32} className="text-indigo-400" />
            Data Catalog & Upload History
          </h1>
          <p className="text-slate-400 mt-1">Track dataset lineage, versions, and quality metrics</p>
        </div>
        
        <div className="flex gap-4 items-center">
          <div className="relative">
            <Search size={18} className="absolute left-3 top-1/2 transform -translate-y-1/2 text-slate-400" />
            <input 
              type="text" 
              placeholder="Search datasets..." 
              value={searchQuery}
              onChange={(e) => setSearchQuery(e.target.value)}
              className="pl-10 pr-4 py-2 bg-slate-900 border border-slate-700 rounded-lg text-white focus:outline-none focus:border-indigo-500 focus:ring-1 focus:ring-indigo-500 transition-all min-w-[250px]"
            />
          </div>
          <button 
            onClick={fetchDatasets} 
            disabled={loading}
            className="flex items-center gap-2 px-4 py-2 bg-slate-800 hover:bg-slate-700 border border-slate-700 text-white rounded-lg transition-colors disabled:opacity-50"
          >
            <RefreshCw size={16} className={loading ? 'animate-spin' : ''} />
            Refresh
          </button>
        </div>
      </div>

      <div className="flex-1 overflow-auto flex flex-col pb-8">
        {loading ? (
          <div className="grid gap-6">
             {[1, 2, 3].map(i => (
               <div key={i} className="w-full h-40 bg-slate-800/50 animate-pulse rounded-xl border border-slate-700/50"></div>
             ))}
          </div>
        ) : datasets.length === 0 ? (
          <div className="p-12 text-center text-slate-400 bg-slate-800/30 border border-slate-700 rounded-xl flex flex-col items-center">
            <Database size={48} className="opacity-50 mb-4" />
            No datasets found in the catalog.
          </div>
        ) : filteredDatasets.length === 0 ? (
          <div className="p-12 text-center text-slate-400 bg-slate-800/30 border border-slate-700 rounded-xl flex flex-col items-center">
            <Search size={48} className="opacity-50 mb-4" />
            No datasets match your search "{searchQuery}".
          </div>
        ) : (
          <div className="grid gap-6">
            {filteredDatasets.map((dataset) => (
              <div key={dataset.id} className="bg-slate-800 border border-slate-700 hover:border-indigo-500/50 rounded-xl p-5 flex flex-col gap-4 transition-all duration-300 hover:shadow-lg hover:-translate-y-1 group">
                <div className="flex justify-between items-start">
                  <div className="flex items-center gap-4">
                    <div className="w-12 h-12 rounded-xl bg-indigo-500/10 border border-indigo-500/20 flex items-center justify-center group-hover:bg-indigo-500/20 transition-colors">
                      <HardDrive size={24} className="text-indigo-400" />
                    </div>
                    <div>
                      <h3 className="text-lg font-semibold text-white">{dataset.original_filename || dataset.name}</h3>
                      <div className="flex items-center gap-4 mt-1">
                        <span className="text-sm text-slate-400">Added: {new Date(dataset.created_at).toLocaleString()}</span>
                        <span className="flex items-center gap-1 text-sm text-emerald-400 font-medium">
                          <GitCommit size={14} /> v{dataset.version}
                        </span>
                      </div>
                    </div>
                  </div>
                  
                  <div className={`px-3 py-1 rounded-full text-xs font-bold uppercase tracking-wider border ${dataset.status === 'SUCCESS' ? 'bg-emerald-500/10 border-emerald-500/20 text-emerald-400' : 'bg-amber-500/10 border-amber-500/20 text-amber-400'}`}>
                    {dataset.status}
                  </div>
                </div>

                <div className="grid grid-cols-4 gap-4 p-4 bg-slate-900/50 rounded-lg border border-slate-700/50">
                  <div>
                    <div className="text-xs text-slate-500 uppercase tracking-wider mb-1">File Size</div>
                    <div className="text-white font-semibold">{formatBytes(dataset.file_size_bytes)}</div>
                  </div>
                  <div>
                    <div className="text-xs text-slate-500 uppercase tracking-wider mb-1">Rows</div>
                    <div className="text-white font-semibold">{dataset.row_count ? dataset.row_count.toLocaleString() : 'N/A'}</div>
                  </div>
                  <div>
                    <div className="text-xs text-slate-500 uppercase tracking-wider mb-1">Columns</div>
                    <div className="text-white font-semibold">{dataset.column_count || 'N/A'}</div>
                  </div>
                  <div>
                    <div className="text-xs text-slate-500 uppercase tracking-wider mb-1">Quality Score</div>
                    <div className={`font-semibold flex items-center gap-1 ${dataset.data_quality_score > 80 ? 'text-emerald-400' : 'text-amber-400'}`}>
                      {dataset.data_quality_score ? `${dataset.data_quality_score}%` : 'Pending'}
                      {dataset.data_quality_score > 80 && <ShieldCheck size={14} />}
                    </div>
                  </div>
                </div>
                
                {dataset.file_hash && (
                  <div className="text-xs text-slate-400 font-mono p-3 bg-slate-900/80 rounded-lg border border-slate-700/50">
                    <span className="text-indigo-400 font-semibold mr-2">SHA-256:</span>
                    {dataset.file_hash}
                  </div>
                )}
              </div>
            ))}
          </div>
        )}
      </div>
    </div>
  );
};

export default UploadHistory;
