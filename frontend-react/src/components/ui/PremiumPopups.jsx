import React, { useEffect, useState } from 'react';
import { Player } from '@lottiefiles/react-lottie-player';
import confetti from 'canvas-confetti';
import { X } from 'lucide-react';

/**
 * Trigger a confetti celebration
 */
export const triggerConfetti = () => {
  const duration = 3 * 1000;
  const animationEnd = Date.now() + duration;
  const defaults = { startVelocity: 30, spread: 360, ticks: 60, zIndex: 10000 };

  const randomInRange = (min, max) => Math.random() * (max - min) + min;

  const interval = setInterval(function() {
    const timeLeft = animationEnd - Date.now();

    if (timeLeft <= 0) {
      return clearInterval(interval);
    }

    const particleCount = 50 * (timeLeft / duration);
    confetti(Object.assign({}, defaults, { particleCount, origin: { x: randomInRange(0.1, 0.3), y: Math.random() - 0.2 } }));
    confetti(Object.assign({}, defaults, { particleCount, origin: { x: randomInRange(0.7, 0.9), y: Math.random() - 0.2 } }));
  }, 250);
};

/**
 * Processing / Loading Popup with Lottie
 */
export const LottieProcessingPopup = ({ message = "AI is Thinking...", subMessage = "Analyzing your data..." }) => {
  return (
    <div className="glass-popup-overlay">
      <div className="glass-popup-content text-center">
        <div className="w-48 h-48 mx-auto">
          <Player
            autoplay
            loop
            src="https://assets10.lottiefiles.com/packages/lf20_1p8b0qsd.json"
            style={{ height: '100%', width: '100%' }}
          />
        </div>
        <h3 className="text-xl font-bold mt-4 text-white">{message}</h3>
        <p className="text-slate-400 mt-2">{subMessage}</p>
      </div>
    </div>
  );
};

/**
 * Premium Glassmorphism Offer Modal
 */
export const GlassOfferModal = ({ title, description, ctaText, onClose, onAction }) => {
  return (
    <div className="glass-popup-overlay">
      <div className="glass-popup-content relative">
        <button onClick={onClose} className="absolute top-4 right-4 text-slate-400 hover:text-white transition-colors">
          <X size={20} />
        </button>
        <div className="text-center mt-2">
          <span className="text-5xl block mb-4">💎</span>
          <h2 className="text-2xl font-bold text-white mb-2">{title}</h2>
          <p className="text-slate-300 mb-6">{description}</p>
          <button 
            onClick={onAction}
            className="w-full py-3 bg-gradient-to-r from-indigo-600 to-purple-600 hover:from-indigo-500 hover:to-purple-500 text-white rounded-xl font-bold shadow-[0_0_20px_rgba(124,77,255,0.4)] transition-all transform hover:scale-105"
          >
            {ctaText}
          </button>
        </div>
      </div>
    </div>
  );
};

/**
 * 3D Flip Alert
 */
export const FlipAlert = ({ message, type = 'info', onClose }) => {
  const isError = type === 'error';
  return (
    <div className="fixed inset-0 bg-black/40 z-[9999] flex items-center justify-center p-4 backdrop-blur-sm">
      <div className={`flip-popup relative w-full max-w-sm rounded-2xl p-6 shadow-2xl ${isError ? 'bg-red-900 border-red-500' : 'bg-indigo-900 border-indigo-500'} border-2`}>
         <button onClick={onClose} className="absolute top-3 right-3 text-white/70 hover:text-white">
          <X size={18} />
        </button>
        <div className="text-center text-white">
          <div className="text-4xl mb-3">{isError ? '⚠️' : '🔔'}</div>
          <h3 className="font-bold text-lg">{isError ? 'Action Required' : 'Notice'}</h3>
          <p className="text-sm opacity-90 mt-2">{message}</p>
        </div>
      </div>
    </div>
  );
};
