import React, { useState, useEffect } from 'react';
import { BrowserRouter, Routes, Route, Navigate, useLocation, useNavigate } from 'react-router-dom';
import { TrendingUp, Lightbulb, AlertTriangle, Activity, ShieldCheck, Network, FileText, PieChart, Upload, Database, Settings2, Bot, MessageSquare, Menu, X, Zap } from 'lucide-react';
import './index.css';

import ForecastingDashboard from './pages/ForecastingDashboard';
import RecommendationDashboard from './pages/RecommendationDashboard';
import AnomalyDashboard from './pages/AnomalyDashboard';
import SimulationDashboard from './pages/SimulationDashboard';
import HealthScoreDashboard from './pages/HealthScoreDashboard';
import DataHub from './pages/DataHub';
import ReportsDashboard from './pages/ReportsDashboard';
import DigitalTwinDashboard from './pages/DigitalTwinDashboard';
import ComplianceDashboard from './pages/ComplianceDashboard';
import AnalyticsDashboard from './pages/AnalyticsDashboard';
import Settings from './pages/Settings';
import UploadHistory from './pages/UploadHistory';
import UsageDashboard from './pages/UsageDashboard';
import { ToastContainer } from './components/ui/Toast';
import ChatInterface from './components/ChatInterface';

const SidebarItem = ({ icon: Icon, label, active, onClick, to }) => {
  const navigate = useNavigate();
  return (
    <div
      onClick={() => {
        onClick();
        navigate(to);
      }}
      className={`sidebar-item flex items-center gap-3 p-3 rounded-xl cursor-pointer transition-all duration-300 ${
        active 
          ? 'bg-gradient-to-r from-indigo-600 to-purple-600 text-white shadow-lg' 
          : 'text-gray-400 hover:text-white hover:bg-white/5'
      }`}
    >
      <Icon size={20} className={active ? 'text-white' : ''} />
      <span className="font-medium text-sm">{label}</span>
    </div>
  );
};

const AppLayout = () => {
  const [mobileMenuOpen, setMobileMenuOpen] = useState(false);
  const [isChatOpen, setIsChatOpen] = useState(false);
  const location = useLocation();

  const tabs = [
    { id: '/data', icon: Upload, label: 'Upload Data' },
    { id: '/history', icon: Database, label: 'Data Catalog' },
    { id: '/forecasting', icon: TrendingUp, label: 'Demand Forecasting' },
    { id: '/recommendation', icon: Lightbulb, label: 'Recommendations' },
    { id: '/anomaly', icon: AlertTriangle, label: 'Anomaly Detection' },
    { id: '/simulation', icon: Activity, label: 'Business Simulation' },
    { id: '/digital-twin', icon: Network, label: 'Digital Twin' },
    { id: '/health', icon: ShieldCheck, label: 'Health Score' },
    { id: '/compliance', icon: FileText, label: 'Compliance' },
    { id: '/reports', icon: PieChart, label: 'Reports' },
    { id: '/usage', icon: Zap, label: 'API Usage' },
    { id: '/settings', icon: Settings2, label: 'Settings' }
  ];

  return (
    <div className="flex h-screen w-full bg-slate-950 text-white overflow-hidden">
      {/* Mobile Hamburger Button */}
      <button 
        onClick={() => setMobileMenuOpen(!mobileMenuOpen)}
        className="md:hidden fixed top-4 left-4 z-50 p-2 bg-indigo-600 text-white rounded-lg shadow-lg hamburger-btn"
      >
        {mobileMenuOpen ? <X size={20} /> : <Menu size={20} />}
      </button>

      {/* Mobile Overlay */}
      {mobileMenuOpen && (
        <div 
          className="md:hidden fixed inset-0 bg-black/60 z-[35] backdrop-blur-sm transition-opacity"
          onClick={() => setMobileMenuOpen(false)}
        />
      )}

      <div className={`${mobileMenuOpen ? 'translate-x-0' : '-translate-x-full'} md:translate-x-0 transition-transform duration-300 fixed md:relative z-40 w-64 h-full bg-slate-900 border-r border-slate-800 flex flex-col`}>
        <div className="p-6 pb-2">
          <div className="flex items-center gap-3 text-white mb-8">
            <div className="p-2 rounded-xl bg-indigo-600 shadow-lg">
              <Bot size={28} />
            </div>
            <div>
              <h1 className="font-bold text-xl tracking-tight">IntelliInsight</h1>
              <span className="text-xs text-indigo-300 font-medium">Enterprise AI</span>
            </div>
          </div>
        </div>

        <nav className="flex-1 px-4 space-y-1 overflow-y-auto">
          {tabs.map((tab) => (
            <SidebarItem
              key={tab.id}
              icon={tab.icon}
              label={tab.label}
              active={location.pathname === tab.id}
              onClick={() => setMobileMenuOpen(false)}
              to={tab.id}
            />
          ))}
        </nav>
      </div>

      <div className="flex-1 flex flex-col h-full relative overflow-hidden bg-slate-950">
        <main className="flex-1 overflow-auto p-6 page-enter">
          <Routes>
            <Route path="/" element={<Navigate to="/data" replace />} />
            <Route path="/forecasting" element={<ForecastingDashboard />} />
            <Route path="/recommendation" element={<RecommendationDashboard />} />
            <Route path="/anomaly" element={<AnomalyDashboard />} />
            <Route path="/simulation" element={<SimulationDashboard />} />
            <Route path="/health" element={<HealthScoreDashboard />} />
            <Route path="/digital-twin" element={<DigitalTwinDashboard />} />
            <Route path="/compliance" element={<ComplianceDashboard />} />
            <Route path="/reports" element={<ReportsDashboard />} />
            <Route path="/data" element={<DataHub />} />
            <Route path="/analytics" element={<AnalyticsDashboard />} />
            <Route path="/history" element={<UploadHistory />} />
            <Route path="/settings" element={<Settings />} />
            <Route path="/usage" element={<UsageDashboard />} />
          </Routes>
        </main>
        
        {/* Chat Interface Toggle Button */}
        <button
          onClick={() => setIsChatOpen(!isChatOpen)}
          className="fixed bottom-6 right-6 p-4 bg-gradient-to-r from-indigo-600 to-purple-600 text-white rounded-full shadow-[0_4px_20px_rgba(124,77,255,0.4)] hover:shadow-[0_4px_25px_rgba(124,77,255,0.6)] transform hover:scale-105 transition-all z-[60]"
        >
          <MessageSquare size={24} />
        </button>

        {/* The ChatInterface Component */}
        {isChatOpen && <ChatInterface onClose={() => setIsChatOpen(false)} />}
      </div>
      <ToastContainer />
    </div>
  );
};

export default function App() {
  React.useEffect(() => {
    const savedTheme = localStorage.getItem('theme') || 'dark';
    document.documentElement.classList.toggle('light-theme', savedTheme === 'light');
  }, []);

  return (
    <BrowserRouter>
      <AppLayout />
    </BrowserRouter>
  );
}
