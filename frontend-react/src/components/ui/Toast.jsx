import React, { useState, useEffect } from 'react';
import { CheckCircle, AlertTriangle, Info, X } from 'lucide-react';

let toastId = 0;
let addToastFunc = null;

// Global toast trigger
export const toast = (message, type = 'info', duration = 4000) => {
  if (addToastFunc) {
    addToastFunc(message, type, duration);
  }
};

export function ToastContainer() {
  const [toasts, setToasts] = useState([]);

  useEffect(() => {
    addToastFunc = (message, type, duration) => {
      const id = ++toastId;
      const newToast = { id, message, type, isExiting: false };
      
      setToasts(prev => [...prev, newToast]);

      setTimeout(() => {
        triggerExit(id);
      }, duration);
    };
  }, []);

  const triggerExit = (id) => {
    setToasts(prev => prev.map(t => t.id === id ? { ...t, isExiting: true } : t));
    // Wait for exit animation to finish before removing from DOM
    setTimeout(() => {
      setToasts(prev => prev.filter(t => t.id !== id));
    }, 400); 
  };

  return (
    <div className="fixed top-4 right-4 z-50 flex flex-col gap-2">
      {toasts.map(t => (
        <div 
          key={t.id} 
          className={`flex items-center gap-3 px-4 py-3 rounded-lg shadow-lg border text-sm font-medium transition-all duration-300 transform 
            ${t.isExiting ? 'opacity-0 translate-x-8' : 'opacity-100 translate-x-0'}
            ${t.type === 'success' ? 'bg-emerald-900/90 border-emerald-500/50 text-emerald-50' : 
              t.type === 'error' ? 'bg-rose-900/90 border-rose-500/50 text-rose-50' : 
              'bg-slate-800/90 border-slate-600/50 text-slate-50'
            }`}
        >
          <div className="flex-shrink-0">
            {t.type === 'success' && <CheckCircle className="text-emerald-400" size={20} />}
            {t.type === 'error' && <AlertTriangle className="text-rose-400" size={20} />}
            {t.type === 'info' && <Info className="text-indigo-400" size={20} />}
          </div>
          <span className="flex-1">{t.message}</span>
          <button 
            className="flex-shrink-0 opacity-70 hover:opacity-100 transition-opacity" 
            onClick={() => triggerExit(t.id)}
          >
            <X size={16} />
          </button>
        </div>
      ))}
    </div>
  );
}
