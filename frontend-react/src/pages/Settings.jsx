import React, { useState, useEffect, useRef } from 'react';
import { User, Bell, Shield, Palette, Bot, Database, Key, Mail, Zap, LineChart, CheckCircle, ChevronRight, Upload } from 'lucide-react';
import { triggerConfetti } from '../components/ui/PremiumPopups';

export default function Settings() {
  const [activeTab, setActiveTab] = useState('profile');
  const [isSaving, setIsSaving] = useState(false);
  const [notification, setNotification] = useState(null);
  
  // Settings State
  const [settings, setSettings] = useState({
    name: 'John Doe', email: 'john.doe@company.com', profile_photo: null,
    department: 'Analytics', job_title: 'Senior Data Analyst', phone: '+1 234 567 890',
    location: 'New York, USA', bio: 'Data enthusiast with 5+ years of experience in BI and AI.',
    email_alerts: true, push_alerts: true, in_app_alerts: true,
    report_completed: true, anomaly_detected: true, ai_insights: true, notification_frequency: 'Real-time',
    two_factor: true, session_management: true, api_key_rotation: false,
    theme: 'dark', primary_color: '#1a237e', accent_color: '#7c4dff', background_color: '#0b1120', animation_speed: 50, reduced_motion: false,
    ai_model: 'Groq-LLaMA 3.3 70B', temperature: 0.5, max_tokens: 1024, response_style: 'Balanced',
    auto_suggest: true, auto_generate_charts: true, proactive_insights: false,
    default_dataset: 'Sales.csv', rows_to_display: 50, date_format: 'YYYY-MM-DD', number_format: '1,234.56', default_columns: [],
    smtp_server: 'smtp.gmail.com', smtp_port: 587, sender_email: 'noreply@intelliinsight.com', smtp_user: 'your-email@gmail.com', smtp_pass: '', sender_name: 'IntelliInsight AI', enable_email_reports: true, send_daily_digests: true
  });

  const [apiKeys, setApiKeys] = useState([
    { name: "Production App", key: "pk_prod_xxxxxxxx", created: "2024-08-01", status: "Active" },
    { name: "Test App", key: "pk_test_yyyyyyyy", created: "2024-07-15", status: "Active" }
  ]);
  const fileInputRef = useRef(null);

  const showNotification = (msg) => {
    setNotification(msg);
    setTimeout(() => setNotification(null), 3000);
  };

  const handleSettingChange = (key, value) => {
    setSettings(prev => ({ ...prev, [key]: value }));
  };

  const handleSaveAll = () => {
    setIsSaving(true);
    // Simulate save for UI responsiveness
    setTimeout(() => {
      triggerConfetti();
      showNotification("All settings saved successfully!");
      document.documentElement.classList.toggle('light-theme', settings.theme === 'light');
      localStorage.setItem('theme', settings.theme);
      setIsSaving(false);
    }, 800);
  };

  const handleFileChange = (e) => {
    const file = e.target.files[0];
    if (file) {
      const reader = new FileReader();
      reader.onloadend = () => handleSettingChange('profile_photo', reader.result);
      reader.readAsDataURL(file);
    }
  };

  const SidebarItem = ({ id, icon: Icon, label }) => {
    const isActive = activeTab === id;
    return (
      <div 
        className={`flex items-center gap-3 p-3 rounded-xl cursor-pointer transition-all duration-200 ${
          isActive 
            ? 'bg-gradient-to-r from-indigo-600/20 to-purple-600/20 border-l-4 border-indigo-500 text-white shadow-lg' 
            : 'text-slate-400 hover:bg-slate-800/50 hover:text-white border-l-4 border-transparent'
        }`}
        onClick={() => setActiveTab(id)}
      >
        <Icon size={18} className={isActive ? 'text-indigo-400' : ''} />
        <span className="font-medium text-sm flex-1">{label}</span>
        {isActive && <ChevronRight size={16} className="text-indigo-500" />}
      </div>
    );
  };

  return (
    <div className="p-8 max-w-6xl mx-auto h-full flex flex-col">
      <div className="flex justify-between items-center mb-8 bg-gradient-to-br from-indigo-900 to-purple-900 p-8 rounded-2xl shadow-xl">
        <div>
          <h1 className="text-3xl font-bold text-white mb-2 flex items-center gap-2">⚙️ Settings</h1>
          <p className="text-indigo-200">Manage your account preferences and platform settings</p>
        </div>
        
        <div className="flex items-center gap-4">
          {notification && (
            <div className="flex items-center gap-2 px-4 py-2 bg-green-500/20 text-green-400 border border-green-500/30 rounded-xl animate-fade-in">
              <CheckCircle size={18} />
              <span className="text-sm font-medium">{notification}</span>
            </div>
          )}
          <button 
            onClick={handleSaveAll}
            disabled={isSaving}
            className="px-6 py-2.5 bg-white text-indigo-900 hover:bg-indigo-50 rounded-xl font-bold shadow-lg transition-all transform hover:scale-105 disabled:opacity-50 flex items-center gap-2"
          >
            {isSaving ? 'Saving...' : '💾 Save All Changes'}
          </button>
        </div>
      </div>

      <div className="flex gap-8 flex-1 overflow-hidden">
        {/* Sidebar */}
        <div className="w-64 flex flex-col gap-2 shrink-0 overflow-y-auto custom-scrollbar pr-2">
          <SidebarItem id="profile" icon={User} label="Profile Details" />
          <SidebarItem id="notifications" icon={Bell} label="Notifications" />
          <SidebarItem id="security" icon={Shield} label="Security" />
          <SidebarItem id="appearance" icon={Palette} label="Appearance" />
          <SidebarItem id="ai" icon={Bot} label="AI Assistant" />
          <SidebarItem id="data" icon={Database} label="Data Preferences" />
          <SidebarItem id="api" icon={Key} label="API Keys" />
          <SidebarItem id="email" icon={Mail} label="Email Settings" />
          <SidebarItem id="integrations" icon={Zap} label="Integrations" />
          <SidebarItem id="usage" icon={LineChart} label="Usage Stats" />
          
          <div className="mt-4 p-4 bg-indigo-900/20 border border-indigo-500/20 rounded-xl">
            <p className="text-xs text-indigo-300 flex items-center gap-2">
              <span className="text-lg">💡</span> Changes are auto-saved
            </p>
          </div>
        </div>

        {/* Content Area */}
        <div className="flex-1 bg-slate-800/50 border border-white/10 rounded-2xl p-8 overflow-y-auto custom-scrollbar shadow-2xl relative">
          
          {/* PROFILE TAB */}
          {activeTab === 'profile' && (
            <div className="animate-fade-in space-y-8">
              <h2 className="text-2xl font-bold text-white mb-6">👤 Profile Details</h2>
              <div className="grid grid-cols-3 gap-8">
                <div className="col-span-1 flex flex-col items-center border-r border-white/10 pr-8">
                  <div className="w-32 h-32 rounded-full border-4 border-white/10 bg-gradient-to-br from-indigo-600 to-purple-600 flex items-center justify-center text-5xl shadow-2xl relative group mb-4">
                    {settings.profile_photo ? (
                      <img src={settings.profile_photo} alt="Avatar" className="w-full h-full object-cover rounded-full" />
                    ) : '👤'}
                    <div onClick={() => fileInputRef.current?.click()} className="absolute inset-0 bg-black/50 rounded-full flex items-center justify-center opacity-0 group-hover:opacity-100 transition-opacity cursor-pointer">
                      <Upload size={24} className="text-white" />
                    </div>
                  </div>
                  <h3 className="text-xl font-bold text-white text-center">{settings.name}</h3>
                  <p className="text-slate-400 text-sm text-center">{settings.job_title}</p>
                </div>
                
                <div className="col-span-2 grid grid-cols-2 gap-6">
                  <div>
                    <label className="block text-slate-400 text-sm mb-2">Full Name</label>
                    <input type="text" value={settings.name} onChange={e => handleSettingChange('name', e.target.value)} className="w-full bg-slate-900 border border-slate-700 rounded-lg px-4 py-2 text-white focus:border-indigo-500 focus:outline-none" />
                  </div>
                  <div>
                    <label className="block text-slate-400 text-sm mb-2">Email Address</label>
                    <input type="email" value={settings.email} onChange={e => handleSettingChange('email', e.target.value)} className="w-full bg-slate-900 border border-slate-700 rounded-lg px-4 py-2 text-white focus:border-indigo-500 focus:outline-none" />
                  </div>
                  <div>
                    <label className="block text-slate-400 text-sm mb-2">Department</label>
                    <input type="text" value={settings.department} onChange={e => handleSettingChange('department', e.target.value)} className="w-full bg-slate-900 border border-slate-700 rounded-lg px-4 py-2 text-white focus:border-indigo-500 focus:outline-none" />
                  </div>
                  <div>
                    <label className="block text-slate-400 text-sm mb-2">Job Title</label>
                    <input type="text" value={settings.job_title} onChange={e => handleSettingChange('job_title', e.target.value)} className="w-full bg-slate-900 border border-slate-700 rounded-lg px-4 py-2 text-white focus:border-indigo-500 focus:outline-none" />
                  </div>
                  <div>
                    <label className="block text-slate-400 text-sm mb-2">Phone</label>
                    <input type="text" value={settings.phone} onChange={e => handleSettingChange('phone', e.target.value)} className="w-full bg-slate-900 border border-slate-700 rounded-lg px-4 py-2 text-white focus:border-indigo-500 focus:outline-none" />
                  </div>
                  <div>
                    <label className="block text-slate-400 text-sm mb-2">Location</label>
                    <input type="text" value={settings.location} onChange={e => handleSettingChange('location', e.target.value)} className="w-full bg-slate-900 border border-slate-700 rounded-lg px-4 py-2 text-white focus:border-indigo-500 focus:outline-none" />
                  </div>
                  <div className="col-span-2">
                    <label className="block text-slate-400 text-sm mb-2">Professional Bio</label>
                    <textarea rows="3" value={settings.bio} onChange={e => handleSettingChange('bio', e.target.value)} className="w-full bg-slate-900 border border-slate-700 rounded-lg px-4 py-2 text-white focus:border-indigo-500 focus:outline-none"></textarea>
                  </div>
                  <div className="col-span-2">
                    <button onClick={handleSaveAll} className="bg-indigo-600 hover:bg-indigo-700 text-white px-6 py-2 rounded-lg font-semibold transition-colors">💾 Save Profile</button>
                  </div>
                </div>
              </div>
              <input type="file" ref={fileInputRef} onChange={handleFileChange} accept="image/*" className="hidden" />
            </div>
          )}

          {/* NOTIFICATIONS TAB */}
          {activeTab === 'notifications' && (
            <div className="animate-fade-in space-y-6">
              <h2 className="text-2xl font-bold text-white mb-6">🔔 Notification Preferences</h2>
              
              <div className="grid grid-cols-2 gap-8">
                <div className="space-y-4">
                  <h3 className="text-indigo-400 font-semibold mb-2">Channels</h3>
                  {[
                    { key: 'email_alerts', label: '📧 Email Notifications' },
                    { key: 'push_alerts', label: '📱 Push Notifications' },
                    { key: 'in_app_alerts', label: '💬 In-App Notifications' }
                  ].map(item => (
                    <label key={item.key} className="flex items-center justify-between p-4 bg-slate-900/50 rounded-xl border border-white/5 cursor-pointer hover:border-indigo-500/30 transition-colors">
                      <span className="text-slate-300 font-medium">{item.label}</span>
                      <input type="checkbox" checked={settings[item.key]} onChange={e => handleSettingChange(item.key, e.target.checked)} className="w-5 h-5 accent-indigo-500 cursor-pointer" />
                    </label>
                  ))}
                </div>

                <div className="space-y-4">
                  <h3 className="text-indigo-400 font-semibold mb-2">Events</h3>
                  {[
                    { key: 'report_completed', label: '📊 Report Completed' },
                    { key: 'anomaly_detected', label: '🔍 Anomaly Detected' },
                    { key: 'ai_insights', label: '🤖 AI Insights Available' }
                  ].map(item => (
                    <label key={item.key} className="flex items-center justify-between p-4 bg-slate-900/50 rounded-xl border border-white/5 cursor-pointer hover:border-indigo-500/30 transition-colors">
                      <span className="text-slate-300 font-medium">{item.label}</span>
                      <input type="checkbox" checked={settings[item.key]} onChange={e => handleSettingChange(item.key, e.target.checked)} className="w-5 h-5 accent-indigo-500 cursor-pointer" />
                    </label>
                  ))}
                </div>
              </div>
              
              <div className="mt-6 pt-6 border-t border-white/10">
                <label className="block text-slate-400 text-sm mb-2">Notification Frequency</label>
                <select value={settings.notification_frequency} onChange={e => handleSettingChange('notification_frequency', e.target.value)} className="bg-slate-900 border border-slate-700 rounded-lg px-4 py-2 text-white focus:border-indigo-500 focus:outline-none w-64">
                  <option>Real-time</option>
                  <option>Daily Digest</option>
                  <option>Weekly Summary</option>
                </select>
              </div>
              <button onClick={handleSaveAll} className="mt-4 bg-indigo-600 hover:bg-indigo-700 text-white px-6 py-2 rounded-lg font-semibold transition-colors">💾 Save Notifications</button>
            </div>
          )}

          {/* SECURITY TAB */}
          {activeTab === 'security' && (
            <div className="animate-fade-in space-y-6">
              <h2 className="text-2xl font-bold text-white mb-6">🔒 Security Settings</h2>
              
              <div className="grid grid-cols-2 gap-6 mb-8">
                <div>
                  <label className="block text-slate-400 text-sm mb-2">Current Password</label>
                  <input type="password" value="********" readOnly className="w-full bg-slate-900 border border-slate-700 rounded-lg px-4 py-2 text-slate-500 cursor-not-allowed mb-4" />
                  <label className="block text-slate-400 text-sm mb-2">New Password</label>
                  <input type="password" placeholder="Enter new password" className="w-full bg-slate-900 border border-slate-700 rounded-lg px-4 py-2 text-white focus:border-indigo-500 focus:outline-none mb-4" />
                </div>
                <div>
                  <label className="block text-slate-400 text-sm mb-2 invisible">Spacer</label>
                  <div className="h-[42px] mb-4"></div>
                  <label className="block text-slate-400 text-sm mb-2">Confirm New Password</label>
                  <input type="password" placeholder="Confirm password" className="w-full bg-slate-900 border border-slate-700 rounded-lg px-4 py-2 text-white focus:border-indigo-500 focus:outline-none mb-4" />
                </div>
              </div>

              <div className="border-t border-white/10 pt-6 space-y-4">
                {[
                  { key: 'two_factor', label: '🔐 Two-Factor Authentication (2FA)' },
                  { key: 'session_management', label: '📱 Session Management' },
                  { key: 'api_key_rotation', label: '🔑 API Key Rotation' }
                ].map(item => (
                  <label key={item.key} className="flex items-center justify-between p-4 bg-slate-900/50 rounded-xl border border-white/5 cursor-pointer hover:border-indigo-500/30 transition-colors">
                    <span className="text-slate-300 font-medium">{item.label}</span>
                    <div className={`w-12 h-6 rounded-full transition-colors relative ${settings[item.key] ? 'bg-indigo-500' : 'bg-slate-600'}`}>
                      <div className={`absolute top-1 left-1 bg-white w-4 h-4 rounded-full transition-transform ${settings[item.key] ? 'translate-x-6' : ''}`}></div>
                      <input type="checkbox" className="hidden" checked={settings[item.key]} onChange={e => handleSettingChange(item.key, e.target.checked)} />
                    </div>
                  </label>
                ))}
              </div>
              <button onClick={handleSaveAll} className="mt-4 bg-indigo-600 hover:bg-indigo-700 text-white px-6 py-2 rounded-lg font-semibold transition-colors">🔄 Update Security</button>
            </div>
          )}

          {/* APPEARANCE TAB */}
          {activeTab === 'appearance' && (
            <div className="animate-fade-in space-y-6">
              <h2 className="text-2xl font-bold text-white mb-6">🎨 Appearance Settings</h2>
              
              <div className="mb-6">
                <label className="block text-slate-400 text-sm mb-2">Theme</label>
                <select value={settings.theme} onChange={e => handleSettingChange('theme', e.target.value)} className="bg-slate-900 border border-slate-700 rounded-lg px-4 py-2 text-white focus:border-indigo-500 focus:outline-none w-64">
                  <option value="light">Light</option>
                  <option value="dark">Dark</option>
                  <option value="system">System</option>
                  <option value="corporate">Corporate</option>
                  <option value="midnight">Midnight</option>
                </select>
              </div>

              <div className="grid grid-cols-3 gap-6 mb-8">
                <div>
                  <label className="block text-slate-400 text-sm mb-2">Primary Color</label>
                  <div className="flex items-center gap-3 bg-slate-900 p-2 rounded-lg border border-slate-700">
                    <input type="color" value={settings.primary_color} onChange={e => handleSettingChange('primary_color', e.target.value)} className="w-8 h-8 rounded cursor-pointer bg-transparent border-0 p-0" />
                    <span className="text-slate-300 font-mono text-sm">{settings.primary_color}</span>
                  </div>
                </div>
                <div>
                  <label className="block text-slate-400 text-sm mb-2">Accent Color</label>
                  <div className="flex items-center gap-3 bg-slate-900 p-2 rounded-lg border border-slate-700">
                    <input type="color" value={settings.accent_color} onChange={e => handleSettingChange('accent_color', e.target.value)} className="w-8 h-8 rounded cursor-pointer bg-transparent border-0 p-0" />
                    <span className="text-slate-300 font-mono text-sm">{settings.accent_color}</span>
                  </div>
                </div>
                <div>
                  <label className="block text-slate-400 text-sm mb-2">Background Color</label>
                  <div className="flex items-center gap-3 bg-slate-900 p-2 rounded-lg border border-slate-700">
                    <input type="color" value={settings.background_color} onChange={e => handleSettingChange('background_color', e.target.value)} className="w-8 h-8 rounded cursor-pointer bg-transparent border-0 p-0" />
                    <span className="text-slate-300 font-mono text-sm">{settings.background_color}</span>
                  </div>
                </div>
              </div>

              <div>
                <label className="block text-slate-400 text-sm mb-2">Animation Speed ({settings.animation_speed}%)</label>
                <input type="range" min="0" max="100" value={settings.animation_speed} onChange={e => handleSettingChange('animation_speed', e.target.value)} className="w-full accent-indigo-500" />
              </div>
              
              <label className="flex items-center gap-3 mt-4 cursor-pointer text-slate-300 p-4 bg-slate-900/50 rounded-xl border border-white/5">
                <div className={`w-12 h-6 rounded-full transition-colors relative ${settings.reduced_motion ? 'bg-indigo-500' : 'bg-slate-600'}`}>
                  <div className={`absolute top-1 left-1 bg-white w-4 h-4 rounded-full transition-transform ${settings.reduced_motion ? 'translate-x-6' : ''}`}></div>
                  <input type="checkbox" className="hidden" checked={settings.reduced_motion} onChange={e => handleSettingChange('reduced_motion', e.target.checked)} />
                </div>
                🔘 Reduced Motion
              </label>
              <button onClick={handleSaveAll} className="mt-4 bg-indigo-600 hover:bg-indigo-700 text-white px-6 py-2 rounded-lg font-semibold transition-colors">💾 Apply Theme</button>
            </div>
          )}

          {/* AI ASSISTANT TAB */}
          {activeTab === 'ai' && (
            <div className="animate-fade-in space-y-6">
              <h2 className="text-2xl font-bold text-white mb-6">🤖 AI Assistant Settings</h2>
              
              <div className="grid grid-cols-2 gap-8">
                <div className="space-y-6">
                  <div>
                    <label className="block text-slate-400 text-sm mb-2">AI Model</label>
                    <select value={settings.ai_model} onChange={e => handleSettingChange('ai_model', e.target.value)} className="w-full bg-slate-900 border border-slate-700 rounded-lg px-4 py-2 text-white focus:border-indigo-500 focus:outline-none">
                      <option>Groq-LLaMA 3.3 70B</option>
                      <option>Groq-LLaMA 3.1 8B</option>
                      <option>GPT-4</option>
                      <option>Claude</option>
                    </select>
                  </div>
                  <div>
                    <label className="block text-slate-400 text-sm mb-2">Temperature ({settings.temperature})</label>
                    <input type="range" min="0" max="1" step="0.1" value={settings.temperature} onChange={e => handleSettingChange('temperature', parseFloat(e.target.value))} className="w-full accent-purple-500" />
                  </div>
                </div>
                
                <div className="space-y-6">
                  <div>
                    <label className="block text-slate-400 text-sm mb-2">Max Tokens ({settings.max_tokens})</label>
                    <input type="range" min="128" max="4096" step="128" value={settings.max_tokens} onChange={e => handleSettingChange('max_tokens', parseInt(e.target.value))} className="w-full accent-purple-500" />
                  </div>
                  <div>
                    <label className="block text-slate-400 text-sm mb-2">Response Style</label>
                    <select value={settings.response_style} onChange={e => handleSettingChange('response_style', e.target.value)} className="w-full bg-slate-900 border border-slate-700 rounded-lg px-4 py-2 text-white focus:border-indigo-500 focus:outline-none">
                      <option>Concise</option>
                      <option>Balanced</option>
                      <option>Detailed</option>
                    </select>
                  </div>
                </div>
              </div>
              
              <div className="mt-8 space-y-4 pt-4 border-t border-white/10">
                {[
                  { key: 'auto_suggest', label: '⚡ Auto-Suggest Questions' },
                  { key: 'auto_generate_charts', label: '📊 Auto-Generate Charts' },
                  { key: 'proactive_insights', label: '💡 Proactive Insights' }
                ].map(item => (
                  <label key={item.key} className="flex items-center justify-between p-4 bg-slate-900/50 rounded-xl border border-white/5 cursor-pointer hover:border-purple-500/30 transition-colors">
                    <span className="text-slate-300 font-medium">{item.label}</span>
                    <div className={`w-12 h-6 rounded-full transition-colors relative ${settings[item.key] ? 'bg-purple-500' : 'bg-slate-600'}`}>
                      <div className={`absolute top-1 left-1 bg-white w-4 h-4 rounded-full transition-transform ${settings[item.key] ? 'translate-x-6' : ''}`}></div>
                      <input type="checkbox" className="hidden" checked={settings[item.key]} onChange={e => handleSettingChange(item.key, e.target.checked)} />
                    </div>
                  </label>
                ))}
              </div>
              <button onClick={handleSaveAll} className="mt-4 bg-indigo-600 hover:bg-indigo-700 text-white px-6 py-2 rounded-lg font-semibold transition-colors">💾 Save AI Settings</button>
            </div>
          )}

          {/* DATA PREFERENCES TAB */}
          {activeTab === 'data' && (
            <div className="animate-fade-in space-y-6">
              <h2 className="text-2xl font-bold text-white mb-6">📊 Data Preferences</h2>
              
              <div className="grid grid-cols-2 gap-6">
                <div>
                  <label className="block text-slate-400 text-sm mb-2">Default Dataset</label>
                  <select value={settings.default_dataset} onChange={e => handleSettingChange('default_dataset', e.target.value)} className="w-full bg-slate-900 border border-slate-700 rounded-lg px-4 py-2 text-white focus:border-indigo-500 focus:outline-none">
                    <option>Mall_Customers.csv</option>
                    <option>Sales.csv</option>
                    <option>Comcast_Data.csv</option>
                  </select>
                </div>
                <div>
                  <label className="block text-slate-400 text-sm mb-2">Rows to Display</label>
                  <input type="number" min="10" max="1000" value={settings.rows_to_display} onChange={e => handleSettingChange('rows_to_display', parseInt(e.target.value))} className="w-full bg-slate-900 border border-slate-700 rounded-lg px-4 py-2 text-white focus:border-indigo-500 focus:outline-none" />
                </div>
                <div>
                  <label className="block text-slate-400 text-sm mb-2">Date Format</label>
                  <select value={settings.date_format} onChange={e => handleSettingChange('date_format', e.target.value)} className="w-full bg-slate-900 border border-slate-700 rounded-lg px-4 py-2 text-white focus:border-indigo-500 focus:outline-none">
                    <option>YYYY-MM-DD</option>
                    <option>MM/DD/YYYY</option>
                    <option>DD/MM/YYYY</option>
                  </select>
                </div>
                <div>
                  <label className="block text-slate-400 text-sm mb-2">Number Format</label>
                  <select value={settings.number_format} onChange={e => handleSettingChange('number_format', e.target.value)} className="w-full bg-slate-900 border border-slate-700 rounded-lg px-4 py-2 text-white focus:border-indigo-500 focus:outline-none">
                    <option>1,234.56</option>
                    <option>1.234,56</option>
                    <option>1234.56</option>
                  </select>
                </div>
                <div className="col-span-2 mt-4">
                  <label className="block text-slate-400 text-sm mb-2">Default Columns to Show</label>
                  <select multiple className="w-full bg-slate-900 border border-slate-700 rounded-lg px-4 py-2 text-white focus:border-indigo-500 focus:outline-none h-32">
                    <option>Customer ID</option>
                    <option>Age</option>
                    <option>Income</option>
                    <option>Spending Score</option>
                    <option>Region</option>
                  </select>
                </div>
              </div>
              <button onClick={handleSaveAll} className="mt-4 bg-indigo-600 hover:bg-indigo-700 text-white px-6 py-2 rounded-lg font-semibold transition-colors">💾 Save Data Preferences</button>
            </div>
          )}

          {/* API KEYS TAB */}
          {activeTab === 'api' && (
            <div className="animate-fade-in space-y-6">
              <h2 className="text-2xl font-bold text-white mb-2">🔑 API Keys</h2>
              <div className="bg-yellow-500/10 border border-yellow-500/30 text-yellow-500 p-4 rounded-xl text-sm mb-6">
                ⚠️ Keep your API keys secure. Never share them publicly.
              </div>
              
              <div className="flex gap-4 mb-8">
                <input type="text" placeholder="Key Name (e.g., Production App)" className="flex-1 bg-slate-900 border border-slate-700 rounded-lg px-4 py-2 text-white focus:border-indigo-500 focus:outline-none" />
                <button className="px-6 py-2 bg-indigo-600 hover:bg-indigo-700 text-white rounded-lg font-medium transition-colors">
                  ➕ Generate
                </button>
              </div>

              <div className="space-y-4">
                {apiKeys && apiKeys.map((k, i) => (
                  <div key={i} className="bg-slate-900/50 border border-slate-700 p-4 rounded-xl flex flex-col gap-2">
                    <div className="flex justify-between items-center">
                      <strong className="text-white font-medium">{k.name}</strong>
                      <span className="text-green-400 text-xs font-semibold px-2 py-1 bg-green-500/10 rounded-full flex items-center gap-1">● {k.status}</span>
                    </div>
                    <div className="flex justify-between items-center text-sm text-slate-400">
                      <code className="bg-black/30 px-2 py-1 rounded border border-white/5 font-mono text-xs">{k.key}</code>
                      <span>Created: {k.created}</span>
                    </div>
                  </div>
                ))}
              </div>
            </div>
          )}

          {/* EMAIL SETTINGS TAB */}
          {activeTab === 'email' && (
            <div className="animate-fade-in space-y-6">
              <h2 className="text-2xl font-bold text-white mb-6">📧 Email Settings</h2>
              
              <div className="grid grid-cols-2 gap-6">
                <div>
                  <label className="block text-slate-400 text-sm mb-2">SMTP Server</label>
                  <input type="text" value={settings.smtp_server} onChange={e => handleSettingChange('smtp_server', e.target.value)} className="w-full bg-slate-900 border border-slate-700 rounded-lg px-4 py-2 text-white focus:border-indigo-500 focus:outline-none" />
                </div>
                <div>
                  <label className="block text-slate-400 text-sm mb-2">SMTP Username</label>
                  <input type="text" value={settings.smtp_user} onChange={e => handleSettingChange('smtp_user', e.target.value)} className="w-full bg-slate-900 border border-slate-700 rounded-lg px-4 py-2 text-white focus:border-indigo-500 focus:outline-none" />
                </div>
                <div>
                  <label className="block text-slate-400 text-sm mb-2">SMTP Port</label>
                  <input type="number" value={settings.smtp_port} onChange={e => handleSettingChange('smtp_port', parseInt(e.target.value))} className="w-full bg-slate-900 border border-slate-700 rounded-lg px-4 py-2 text-white focus:border-indigo-500 focus:outline-none" />
                </div>
                <div>
                  <label className="block text-slate-400 text-sm mb-2">SMTP Password</label>
                  <input type="password" value="********" readOnly className="w-full bg-slate-900 border border-slate-700 rounded-lg px-4 py-2 text-white focus:border-indigo-500 focus:outline-none" />
                </div>
                <div>
                  <label className="block text-slate-400 text-sm mb-2">Sender Email</label>
                  <input type="email" value={settings.sender_email} onChange={e => handleSettingChange('sender_email', e.target.value)} className="w-full bg-slate-900 border border-slate-700 rounded-lg px-4 py-2 text-white focus:border-indigo-500 focus:outline-none" />
                </div>
                <div>
                  <label className="block text-slate-400 text-sm mb-2">Sender Name</label>
                  <input type="text" value={settings.sender_name} onChange={e => handleSettingChange('sender_name', e.target.value)} className="w-full bg-slate-900 border border-slate-700 rounded-lg px-4 py-2 text-white focus:border-indigo-500 focus:outline-none" />
                </div>
              </div>

              <div className="border-t border-white/10 pt-6 space-y-4">
                {[
                  { key: 'enable_email_reports', label: '📧 Enable Email Reports' },
                  { key: 'send_daily_digests', label: '📊 Send Daily Digests' }
                ].map(item => (
                  <label key={item.key} className="flex items-center justify-between p-4 bg-slate-900/50 rounded-xl border border-white/5 cursor-pointer hover:border-indigo-500/30 transition-colors">
                    <span className="text-slate-300 font-medium">{item.label}</span>
                    <div className={`w-12 h-6 rounded-full transition-colors relative ${settings[item.key] ? 'bg-indigo-500' : 'bg-slate-600'}`}>
                      <div className={`absolute top-1 left-1 bg-white w-4 h-4 rounded-full transition-transform ${settings[item.key] ? 'translate-x-6' : ''}`}></div>
                      <input type="checkbox" className="hidden" checked={settings[item.key]} onChange={e => handleSettingChange(item.key, e.target.checked)} />
                    </div>
                  </label>
                ))}
              </div>
              <button onClick={handleSaveAll} className="mt-4 bg-indigo-600 hover:bg-indigo-700 text-white px-6 py-2 rounded-lg font-semibold transition-colors">💾 Save Email Settings</button>
            </div>
          )}

          {/* INTEGRATIONS TAB */}
          {activeTab === 'integrations' && (
            <div className="animate-fade-in space-y-6">
              <h2 className="text-2xl font-bold text-white mb-6">⚡ Integrations</h2>
              <div className="space-y-4">
                {[
                  { name: "Slack", status: "Connected", icon: "💬" },
                  { name: "Salesforce", status: "Connected", icon: "📊" },
                  { name: "Google Analytics", status: "Disconnected", icon: "📈" },
                  { name: "Jira", status: "Disconnected", icon: "🎯" },
                  { name: "Zendesk", status: "Connected", icon: "🎫" },
                  { name: "HubSpot", status: "Disconnected", icon: "📧" }
                ].map((int, i) => (
                  <div key={i} className="flex items-center justify-between p-4 bg-slate-900/50 rounded-xl border border-white/5">
                    <div className="flex items-center gap-4">
                      <span className="text-2xl">{int.icon}</span>
                      <span className="text-white font-medium">{int.name}</span>
                    </div>
                    <div className="flex items-center gap-4">
                      <span className={`text-sm ${int.status === 'Connected' ? 'text-green-400' : 'text-slate-500'}`}>
                        ● {int.status}
                      </span>
                      <button className="px-4 py-1.5 border border-indigo-500 text-indigo-400 hover:bg-indigo-500 hover:text-white rounded-lg transition-colors text-sm font-medium">
                        Configure
                      </button>
                    </div>
                  </div>
                ))}
              </div>
            </div>
          )}

          {/* USAGE STATS TAB */}
          {activeTab === 'usage' && (
            <div className="animate-fade-in space-y-8">
              <h2 className="text-2xl font-bold text-white mb-6">📈 Usage Statistics</h2>
              
              <div className="grid grid-cols-4 gap-4">
                <div className="bg-slate-900/50 border border-white/5 p-4 rounded-xl text-center">
                  <div className="text-slate-400 text-sm mb-1">📊 Datasets</div>
                  <div className="text-2xl font-bold text-white">42</div>
                  <div className="text-green-400 text-xs mt-1">+6 this month</div>
                </div>
                <div className="bg-slate-900/50 border border-white/5 p-4 rounded-xl text-center">
                  <div className="text-slate-400 text-sm mb-1">📈 Reports</div>
                  <div className="text-2xl font-bold text-white">156</div>
                  <div className="text-green-400 text-xs mt-1">+12 this month</div>
                </div>
                <div className="bg-slate-900/50 border border-white/5 p-4 rounded-xl text-center">
                  <div className="text-slate-400 text-sm mb-1">💬 Queries</div>
                  <div className="text-2xl font-bold text-white">2,456</div>
                  <div className="text-green-400 text-xs mt-1">+89 this month</div>
                </div>
                <div className="bg-slate-900/50 border border-white/5 p-4 rounded-xl text-center">
                  <div className="text-slate-400 text-sm mb-1">⚡ AI Tokens</div>
                  <div className="text-2xl font-bold text-white">1.2M</div>
                  <div className="text-green-400 text-xs mt-1">+15% this month</div>
                </div>
              </div>

              <div className="border-t border-white/10 pt-6">
                <h3 className="text-lg font-bold text-white mb-4">🕐 Recent Activity</h3>
                <div className="space-y-4">
                  {[
                    { action: "Generated report 'Q3 Sales'", time: "2 hours ago" },
                    { action: "Uploaded dataset 'Customer Data 2024'", time: "5 hours ago" },
                    { action: "AI Query: Show sales by region", time: "1 day ago" },
                    { action: "Created dashboard 'Revenue Overview'", time: "2 days ago" }
                  ].map((act, i) => (
                    <div key={i} className="flex justify-between items-center py-2 border-b border-white/5">
                      <span className="text-slate-300 text-sm">{act.action}</span>
                      <span className="text-slate-500 text-xs">{act.time}</span>
                    </div>
                  ))}
                </div>
              </div>
            </div>
          )}
          
        </div>
      </div>
    </div>
  );
}
