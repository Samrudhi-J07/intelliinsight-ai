import React, { useState, useEffect, useRef } from 'react';
import axios from 'axios';
import { Send, Bot, User, Database, ChevronDown, Zap, Trash2, HelpCircle, BarChart2, AlertCircle, FileText } from 'lucide-react';
import ReactMarkdown from 'react-markdown';
import Plot from 'react-plotly.js';

const API_URL = 'https://intelliinsight-api.onrender.com/api';

const TypewriterMessage = ({ text, onComplete }) => {
  const [displayedText, setDisplayedText] = useState('');
  
  useEffect(() => {
    if (!text) {
      if (onComplete) onComplete();
      return;
    }
    let i = 0;
    const timer = setInterval(() => {
      i += Math.floor(Math.random() * 3) + 2; // Type 2-4 chars at a time
      setDisplayedText(text.substring(0, i));
      if (i >= text.length) {
        setDisplayedText(text);
        clearInterval(timer);
        if (onComplete) onComplete();
      }
    }, 15);
    return () => clearInterval(timer);
  }, [text]);

  return (
    <div className="relative markdown-body-override">
      <ReactMarkdown>{displayedText}</ReactMarkdown>
      {displayedText.length < text.length && (
        <span className="inline-block w-1.5 h-3.5 bg-indigo-400 ml-1 align-middle animate-pulse"></span>
      )}
    </div>
  );
};

export default function ChatInterface({ onClose }) {
  const [messages, setMessages] = useState([
    { 
      role: 'ai', 
      content: "👋 Hello! I'm your AI Assistant powered by Groq's ultra-fast inference technology ⚡.\n\nI can help you with:\n• 📊 Understanding your data\n• 🔧 Using platform tools\n• 📈 Generating insights\n• 🛠️ Troubleshooting issues\n\nWhat would you like to know?" 
    }
  ]);
  const [input, setInput] = useState('');
  const [loading, setLoading] = useState(false);
  const [datasets, setDatasets] = useState([]);
  const [selectedDataset, setSelectedDataset] = useState('');
  const [isDropdownOpen, setIsDropdownOpen] = useState(false);
  const [chatMode, setChatMode] = useState('data'); // 'data' or 'rag'
  
  const messagesEndRef = useRef(null);

  useEffect(() => {
    fetchDatasets();
  }, []);

  const fetchDatasets = async () => {
    try {
      const res = await axios.get(`${API_URL}/datasets`);
      setDatasets(res.data.datasets || res.data); // Handle both formats just in case
      if (res.data.length > 0 || (res.data.datasets && res.data.datasets.length > 0)) {
        const arr = res.data.datasets || res.data;
        setSelectedDataset(arr[0].original_filename || arr[0].name || arr[0]);
      }
    } catch (e) {
      console.error("Failed to fetch datasets", e);
    }
  };

  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  };

  useEffect(() => {
    scrollToBottom();
  }, [messages, loading]);

  const handleSend = async (text = null) => {
    const userMessage = text || input.trim();
    if (!userMessage) return;
    
    if (!text) setInput('');
    
    setMessages(prev => [...prev, { role: 'user', content: userMessage }]);
    setLoading(true);

    try {
      const res = await axios.post(`${API_URL}/chat`, { 
        query: userMessage,
        dataset: selectedDataset,
        mode: chatMode
      });
      
      const botMessage = { 
        role: 'ai', 
        content: res.data.response,
        chart: res.data.chart_json,
        report_markdown: res.data.report_markdown,
        thoughts: res.data.agent_thoughts,
        typing: true
      };
      
      setMessages(prev => [...prev, botMessage]);
    } catch (e) {
      setMessages(prev => [...prev, { role: 'ai', content: "🔧 I'm having trouble connecting to AI. Please try again. Error: " + (e.message || "Unknown"), typing: true }]);
    } finally {
      setLoading(false);
    }
  };

  const handleClearChat = async () => {
    setMessages([
      { role: 'ai', content: '👋 Chat cleared! How can I help you? ⚡' }
    ]);
    try {
      await axios.post(`${API_URL}/chat/clear`);
    } catch(e) {
      console.log("Failed to clear chat memory on server");
    }
  };

  const quickActions = [
    { icon: <HelpCircle size={14} />, label: "How to upload?", value: "How do I upload data?" },
    { icon: <BarChart2 size={14} />, label: "Forecast sales", value: "Forecast my sales" },
    { icon: <AlertCircle size={14} />, label: "Find anomalies", value: "Find anomalies in the dataset" },
    { icon: <FileText size={14} />, label: "Generate report", value: "Generate a summary report" }
  ];

  return (
    <div 
      className="absolute right-0 top-0 h-full w-[420px] bg-slate-900 border-l border-white/10 flex flex-col z-50 shadow-2xl transform transition-transform duration-300"
      style={{ position: 'absolute', right: 0, top: 0, height: '100%', zIndex: 50 }}
    >
      {/* Groq Header */}
      <div className="p-5 border-b border-white/10 bg-gradient-to-br from-indigo-900 to-purple-900 relative overflow-hidden flex flex-col gap-3">
        <div className="absolute right-[-20px] top-1/2 transform -translate-y-1/2 text-8xl opacity-10">⚡</div>
        
        <div className="flex justify-between items-start relative z-10">
          <div className="flex items-center gap-3">
            <div className="w-10 h-10 rounded-full bg-gradient-to-r from-purple-500 to-indigo-500 flex items-center justify-center shadow-[0_0_15px_rgba(124,77,255,0.5)] border border-white/20">
              <Bot size={22} color="white" />
            </div>
            <div>
              <div className="flex items-center gap-2">
                <h3 className="text-white font-bold text-lg">AI Assistant</h3>
              </div>
              <p className="text-xs text-indigo-200 mt-0.5 opacity-80">Ask me anything about your data!</p>
            </div>
          </div>
          
          <div className="flex gap-2">
            <button 
              onClick={handleClearChat}
              className="p-1.5 bg-white/10 hover:bg-white/20 rounded-lg transition-colors text-gray-300 hover:text-white"
              title="Clear Chat"
            >
              <Trash2 size={16} />
            </button>
            <button 
              onClick={onClose}
              className="p-1.5 bg-white/10 hover:bg-red-500/80 rounded-lg transition-colors text-gray-300 hover:text-white"
              title="Close Chat"
            >
              <svg xmlns="http://www.w3.org/2000/svg" width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round"><path d="M18 6 6 18"/><path d="m6 6 12 12"/></svg>
            </button>
          </div>
        </div>
        
        <div className="flex items-center justify-between mt-1 relative z-10">
          <span className="flex items-center gap-1.5 px-2.5 py-1 rounded-full bg-purple-500/30 border border-purple-500/50 text-[10px] font-semibold text-purple-200 uppercase tracking-wider backdrop-blur-sm shadow-[0_0_10px_rgba(124,77,255,0.2)]">
            <Zap size={12} className="text-yellow-400" /> Powered by Groq
          </span>
          
          {/* Dataset Selector Component */}
          <div className="relative">
            <div 
              onClick={() => setIsDropdownOpen(!isDropdownOpen)}
              className="flex items-center gap-1.5 bg-black/30 border border-white/10 rounded-full px-2.5 py-1 cursor-pointer hover:bg-black/50 transition-colors"
            >
              <Database size={10} className="text-indigo-400" />
              <span className="truncate max-w-[100px] text-[11px] text-gray-300 font-medium">
                {selectedDataset || 'Dataset...'}
              </span>
              <ChevronDown size={12} className="text-gray-400" />
            </div>

            {isDropdownOpen && (
              <div className="absolute right-0 top-full mt-2 w-48 bg-slate-800 border border-white/10 rounded-xl shadow-xl z-50 max-h-48 overflow-y-auto">
                {datasets.length === 0 ? (
                  <div className="p-3 text-xs text-gray-400 text-center">No datasets loaded</div>
                ) : (
                  datasets.map((d, i) => {
                    const name = typeof d === 'string' ? d : (d.original_filename || d.name);
                    return (
                      <div 
                        key={i}
                        onClick={() => {
                          setSelectedDataset(name);
                          setIsDropdownOpen(false);
                        }}
                        className="p-2.5 text-xs text-gray-300 hover:bg-indigo-600 hover:text-white cursor-pointer transition-colors truncate border-b border-white/5 last:border-0"
                      >
                        {name}
                      </div>
                    )
                  })
                )}
              </div>
            )}
          </div>
        </div>

        {/* Chat Mode Toggle */}
        <div className="flex bg-black/30 border border-white/10 rounded-lg p-1 mt-2 relative z-10">
          <button 
            onClick={() => setChatMode('data')}
            className={`flex-1 py-1 text-xs font-semibold rounded-md transition-colors ${chatMode === 'data' ? 'bg-indigo-600 text-white shadow-sm' : 'text-gray-400 hover:text-white'}`}
          >
            📊 Data Analytics
          </button>
          <button 
            onClick={() => setChatMode('rag')}
            className={`flex-1 py-1 text-xs font-semibold rounded-md transition-colors ${chatMode === 'rag' ? 'bg-purple-600 text-white shadow-sm' : 'text-gray-400 hover:text-white'}`}
          >
            📚 Document Q&A
          </button>
        </div>
      </div>

      {/* Active Datasets Context Bar */}
      {datasets.length > 0 && (
        <div className="bg-[#0b1120] border-b border-white/5 p-3 flex flex-col gap-2 shadow-sm z-20 relative">
          <div className="text-[10px] uppercase tracking-wider text-indigo-400 font-bold flex items-center gap-1.5">
            <Database size={12} /> Active Context
          </div>
          <div className="flex gap-2 overflow-x-auto pb-1 custom-scrollbar">
            {datasets.map((d, i) => {
              const name = typeof d === 'string' ? d : (d.original_filename || d.name);
              const rows = typeof d === 'object' ? (d.row_count || 0) : 0;
              const cols = typeof d === 'object' ? (d.column_count || 0) : 0;
              return (
                <div key={i} className="flex flex-col bg-white/5 border border-white/10 rounded-lg p-2 min-w-[120px] flex-shrink-0">
                  <div className="text-xs text-gray-200 font-semibold truncate" title={name}>📄 {name}</div>
                  {(rows > 0 || cols > 0) && (
                    <div className="text-[9px] text-gray-500 mt-1 flex justify-between">
                      <span>{rows.toLocaleString()} rows</span>
                      <span>{cols} cols</span>
                    </div>
                  )}
                </div>
              );
            })}
          </div>
        </div>
      )}

      {/* Chat Messages */}
      <div className="flex-1 overflow-y-auto p-4 space-y-5 bg-gradient-to-b from-slate-900 to-[#0f172a] custom-scrollbar">
        {messages.map((msg, i) => (
          <div key={i} className={`flex ${msg.role === 'user' ? 'justify-end' : 'justify-start'} animate-slide-up`}>
            {msg.role === 'ai' && (
              <div className="w-8 h-8 rounded-full bg-gradient-to-br from-purple-500 to-indigo-600 flex items-center justify-center text-white mr-3 shadow-lg border border-white/10 flex-shrink-0 mt-1">
                🤖
              </div>
            )}
            
            <div className={`max-w-[78%] p-3.5 ${
              msg.role === 'user' 
                ? 'bg-gradient-to-br from-indigo-600 to-blue-600 text-white rounded-[20px] rounded-br-[4px] shadow-lg border border-indigo-400/30' 
                : 'bg-white/5 backdrop-blur-xl text-gray-100 rounded-[20px] rounded-bl-[4px] border border-white/10 shadow-[0_4px_20px_rgba(0,0,0,0.1)]'
            }`}>
              <div className="flex items-center gap-2 mb-1.5 opacity-60 text-[10px] font-semibold uppercase tracking-wider">
                {msg.role === 'ai' ? 'Groq Assistant' : 'You'}
              </div>
              
              <div className="text-[13px] leading-relaxed whitespace-pre-wrap">
                {msg.role === 'ai' && msg.typing ? (
                  <TypewriterMessage 
                    text={msg.content} 
                    onComplete={() => {
                      setMessages(prev => {
                        const newMsgs = [...prev];
                        newMsgs[i] = { ...newMsgs[i], typing: false };
                        return newMsgs;
                      });
                    }} 
                  />
                ) : msg.role === 'user' ? (
                  msg.content
                ) : (
                  <div className="prose prose-invert prose-sm max-w-none markdown-body-override">
                    <ReactMarkdown>{msg.content}</ReactMarkdown>
                  </div>
                )}
              </div>
              
              {/* Agent Thoughts Expandable (if any) */}
              {msg.thoughts && msg.thoughts.length > 0 && (
                <div className="mt-3 text-xs bg-black/20 rounded-lg p-2 border border-white/5">
                   <div className="flex items-center gap-1.5 text-indigo-300 font-medium mb-1">
                     <Zap size={12} /> Groq Agents at work:
                   </div>
                   {msg.thoughts.map((t, idx) => (
                     <div key={idx} className="mb-2 last:mb-0">
                       <div className="flex gap-2 text-[11px] text-gray-300">
                         <span className="font-semibold text-purple-400">[{t.agent}]</span> 
                         <span>{t.action}</span>
                       </div>
                       {t.details && t.action !== "Thinking about the query..." && (
                         <div className="ml-6 mt-1 text-[10px] text-gray-500 italic max-h-24 overflow-y-auto bg-black/30 p-1.5 rounded border border-white/5 font-mono">
                           {t.details}
                         </div>
                       )}
                     </div>
                   ))}
                </div>
              )}
              
              {/* Plotly Chart (if any) */}
              {msg.chart && (
                <div className="mt-4 bg-white rounded-xl p-2 overflow-hidden w-full shadow-inner border border-white/20">
                  <Plot
                    data={msg.chart.data}
                    layout={{
                      ...msg.chart.layout, 
                      width: 260, 
                      height: 220, 
                      margin: {l:25, r:10, t:25, b:25},
                      paper_bgcolor: 'transparent',
                      plot_bgcolor: 'transparent'
                    }}
                    config={{displayModeBar: false, responsive: true}}
                  />
                </div>
              )}
              
              {/* Generated Report (if any) */}
              {msg.report_markdown && (
                <div className="mt-4 bg-slate-800/80 rounded-xl p-4 overflow-hidden w-full shadow-inner border border-white/20 prose prose-invert prose-sm max-w-none">
                  <ReactMarkdown>{msg.report_markdown}</ReactMarkdown>
                </div>
              )}
            </div>
          </div>
        ))}
        
        {loading && (
          <div className="flex justify-start animate-slide-up">
            <div className="w-8 h-8 rounded-full bg-gradient-to-br from-purple-500 to-indigo-600 flex items-center justify-center text-white mr-3 shadow-lg border border-white/10 mt-1 flex-shrink-0">
              🤖
            </div>
            <div className="bg-white/5 backdrop-blur-xl border border-white/10 rounded-[20px] rounded-bl-[4px] p-4 flex items-center">
              <div className="flex gap-1.5">
                <span className="w-2 h-2 rounded-full bg-indigo-400 animate-bounce" style={{animationDelay: '0ms'}}></span>
                <span className="w-2 h-2 rounded-full bg-purple-400 animate-bounce" style={{animationDelay: '150ms'}}></span>
                <span className="w-2 h-2 rounded-full bg-indigo-400 animate-bounce" style={{animationDelay: '300ms'}}></span>
              </div>
            </div>
          </div>
        )}
        <div ref={messagesEndRef} />
      </div>

      {/* Quick Actions & Input Box */}
      <div className="p-4 border-t border-white/10 bg-[#0b1120]">
        <div className="flex flex-wrap gap-2 mb-3">
          {quickActions.map((action, i) => (
            <button
              key={i}
              onClick={() => handleSend(action.value)}
              disabled={loading}
              className="flex items-center gap-1.5 px-3 py-1.5 bg-white/5 hover:bg-indigo-600 hover:text-white text-gray-300 rounded-full border border-white/10 text-[11px] font-medium transition-all"
            >
              <span className="text-indigo-400 group-hover:text-white">{action.icon}</span>
              {action.label}
            </button>
          ))}
        </div>
        
        <div className="flex items-center gap-2 bg-black/40 border border-white/10 hover:border-indigo-500/50 rounded-2xl p-1.5 transition-colors focus-within:border-indigo-500 focus-within:bg-black/60 shadow-inner">
          <input
            type="text"
            value={input}
            onChange={e => setInput(e.target.value)}
            onKeyDown={e => e.key === 'Enter' && handleSend()}
            placeholder="Ask me anything... ⚡"
            className="flex-1 bg-transparent px-3 py-2 text-sm text-white placeholder-gray-500 focus:outline-none"
          />
          <button 
            onClick={() => handleSend()}
            disabled={!input.trim() || loading}
            className="p-2.5 rounded-xl bg-gradient-to-br from-indigo-500 to-purple-600 hover:from-indigo-600 hover:to-purple-700 text-white disabled:opacity-50 disabled:cursor-not-allowed transition-all shadow-[0_0_15px_rgba(124,77,255,0.4)] hover:shadow-[0_0_20px_rgba(124,77,255,0.6)]"
          >
            <Send size={16} className={loading ? "animate-pulse" : ""} />
          </button>
        </div>
        <div className="mt-2 text-center text-[9px] text-gray-500">
          Powered by <span className="font-semibold text-indigo-400">Groq LPU Architecture</span>
        </div>
      </div>
      
      <style dangerouslySetInnerHTML={{__html: `
        .custom-scrollbar::-webkit-scrollbar {
          width: 4px;
        }
        .custom-scrollbar::-webkit-scrollbar-track {
          background: transparent;
        }
        .custom-scrollbar::-webkit-scrollbar-thumb {
          background: rgba(255, 255, 255, 0.1);
          border-radius: 4px;
        }
        .custom-scrollbar::-webkit-scrollbar-thumb:hover {
          background: rgba(255, 255, 255, 0.2);
        }
        .animate-slide-up {
          animation: slideUp 0.3s cubic-bezier(0.16, 1, 0.3, 1) forwards;
        }
        @keyframes slideUp {
          from { opacity: 0; transform: translateY(10px); }
          to { opacity: 1; transform: translateY(0); }
        }
        .markdown-body-override p { margin-bottom: 0.5em; }
        .markdown-body-override p:last-child { margin-bottom: 0; }
        .markdown-body-override ul, .markdown-body-override ol { margin-top: 0.25em; margin-bottom: 0.5em; padding-left: 1.5em; }
      `}} />
    </div>
  );
}
