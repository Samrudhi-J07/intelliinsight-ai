import React, { useState, useEffect } from 'react';
import axios from 'axios';
import { Activity, Server, Zap, AlertTriangle, ShieldCheck } from 'lucide-react';
import Card from '../components/ui/Card';

const API_URL = 'https://intelliinsight-api.onrender.com/api';

const UsageDashboard = () => {
  const [usageData, setUsageData] = useState(null);
  const [loading, setLoading] = useState(true);

  const fetchUsage = async () => {
    try {
      const res = await axios.get(`${API_URL}/usage`);
      setUsageData(res.data);
    } catch (err) {
      console.error("Failed to fetch usage metrics", err);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchUsage();
    const interval = setInterval(fetchUsage, 10000); // Poll every 10s
    return () => clearInterval(interval);
  }, []);

  if (loading || !usageData) {
    return (
      <div className="flex-1 flex justify-center items-center">
        <div className="animate-spin rounded-full h-12 w-12 border-t-2 border-b-2 border-indigo-500"></div>
      </div>
    );
  }

  const { total_used, daily_limit, remaining, percentage_used, by_provider, recent_activity } = usageData;
  const totalTokens = Object.values(total_used).reduce((a, b) => a + b, 0);

  return (
    <div className="p-8 space-y-8 animate-in fade-in duration-500">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-3xl font-bold bg-clip-text text-transparent bg-gradient-to-r from-indigo-400 to-cyan-400 flex items-center gap-3">
            <Zap className="text-indigo-400" />
            API Usage & Limits
          </h1>
          <p className="text-gray-400 mt-2">Monitor your Multi-Provider LLM token consumption in real-time.</p>
        </div>
        <div className="flex items-center gap-2 bg-indigo-900/30 px-4 py-2 rounded-full border border-indigo-500/30 text-indigo-300">
          <ShieldCheck size={18} />
          <span className="text-sm font-medium">Smart Router Active</span>
        </div>
      </div>

      {percentage_used > 80 && (
        <div className="bg-orange-500/10 border border-orange-500/50 rounded-xl p-4 flex items-start gap-3">
          <AlertTriangle className="text-orange-400 mt-0.5" />
          <div>
            <h4 className="text-orange-400 font-medium">Usage Warning</h4>
            <p className="text-orange-300/80 text-sm mt-1">
              You are approaching your daily token limit. The Smart Router will automatically fallback to local Ollama models when limits are hit.
            </p>
          </div>
        </div>
      )}

      {/* Metrics Row */}
      <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
        <Card className="bg-slate-800/50 border-slate-700/50 backdrop-blur-xl">
          <div className="p-6">
            <p className="text-sm font-medium text-gray-400 mb-1">Total Tokens Used Today</p>
            <div className="flex items-baseline gap-2">
              <h2 className="text-3xl font-bold text-white">{totalTokens.toLocaleString()}</h2>
              <span className="text-sm text-indigo-400">{percentage_used.toFixed(1)}% of limit</span>
            </div>
            <div className="w-full bg-slate-700 rounded-full h-2 mt-4 overflow-hidden">
              <div 
                className={`h-2 rounded-full ${percentage_used > 80 ? 'bg-orange-500' : 'bg-indigo-500'}`} 
                style={{ width: `${Math.min(percentage_used, 100)}%` }}
              />
            </div>
          </div>
        </Card>
        
        <Card className="bg-slate-800/50 border-slate-700/50 backdrop-blur-xl">
          <div className="p-6">
            <p className="text-sm font-medium text-gray-400 mb-1">Remaining Tokens</p>
            <div className="flex items-baseline gap-2">
              <h2 className="text-3xl font-bold text-white">{remaining.toLocaleString()}</h2>
              <span className="text-sm text-emerald-400">{((remaining / daily_limit) * 100).toFixed(1)}%</span>
            </div>
            <p className="text-xs text-gray-500 mt-4 border-t border-slate-700/50 pt-2">Resets at midnight (UTC)</p>
          </div>
        </Card>
        
        <Card className="bg-slate-800/50 border-slate-700/50 backdrop-blur-xl">
          <div className="p-6">
            <p className="text-sm font-medium text-gray-400 mb-1">Daily Limit</p>
            <div className="flex items-baseline gap-2">
              <h2 className="text-3xl font-bold text-white">{daily_limit.toLocaleString()}</h2>
              <span className="text-sm text-gray-500">tokens</span>
            </div>
            <p className="text-xs text-gray-500 mt-4 border-t border-slate-700/50 pt-2">Across all premium providers</p>
          </div>
        </Card>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        {/* Provider Breakdown */}
        <Card className="bg-slate-800/50 border-slate-700/50 backdrop-blur-xl">
          <div className="flex flex-col space-y-1.5 p-6 pb-2">
            <h3 className="font-semibold leading-none tracking-tight text-lg flex items-center gap-2">
              <Server size={18} className="text-indigo-400" />
              Usage by Provider
            </h3>
          </div>
          <div className="p-6 pt-0 space-y-6">
            {Object.entries(by_provider).map(([provider, tokens]) => {
              const perc = daily_limit > 0 ? (tokens / daily_limit) * 100 : 0;
              return (
                <div key={provider}>
                  <div className="flex justify-between items-center mb-2">
                    <span className="capitalize font-medium text-gray-300">{provider}</span>
                    <span className="text-sm text-gray-400">{tokens.toLocaleString()} ({perc.toFixed(1)}%)</span>
                  </div>
                  <div className="w-full bg-slate-700 rounded-full h-1.5 overflow-hidden">
                    <div 
                      className="h-1.5 rounded-full bg-gradient-to-r from-cyan-400 to-indigo-500"
                      style={{ width: `${Math.min(perc, 100)}%` }}
                    />
                  </div>
                </div>
              );
            })}
          </div>
        </Card>

        {/* Recent Activity Log */}
        <Card className="bg-slate-800/50 border-slate-700/50 backdrop-blur-xl">
          <div className="flex flex-col space-y-1.5 p-6 pb-2">
            <h3 className="font-semibold leading-none tracking-tight text-lg flex items-center gap-2">
              <Activity size={18} className="text-cyan-400" />
              Recent Activity
            </h3>
          </div>
          <div className="p-6 pt-0">
            {recent_activity && recent_activity.length > 0 ? (
              <div className="space-y-4">
                {[...recent_activity].reverse().map((log, idx) => (
                  <div key={idx} className="flex items-center justify-between py-2 border-b border-slate-700/30 last:border-0">
                    <div className="flex items-center gap-3">
                      <div className="w-2 h-2 rounded-full bg-cyan-400"></div>
                      <div>
                        <p className="text-sm font-medium capitalize text-gray-200">{log.provider}</p>
                        <p className="text-xs text-gray-500">
                          Prompt: {log.prompt_tokens} | Response: {log.response_tokens}
                        </p>
                      </div>
                    </div>
                    <div className="text-right">
                      <p className="text-sm font-bold text-indigo-300">{log.total_tokens} tokens</p>
                      <p className="text-xs text-gray-500">
                        {new Date(log.timestamp * 1000).toLocaleTimeString()}
                      </p>
                    </div>
                  </div>
                ))}
              </div>
            ) : (
              <p className="text-gray-500 text-sm text-center py-8">No recent LLM activity</p>
            )}
          </div>
        </Card>
      </div>
    </div>
  );
};

export default UsageDashboard;
