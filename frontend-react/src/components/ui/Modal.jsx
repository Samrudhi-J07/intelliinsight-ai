import React, { useEffect, useState } from 'react';
import { X } from 'lucide-react';

export default function Modal({ isOpen, onClose, title, children, animation = 'scale' }) {
  const [render, setRender] = useState(isOpen);

  useEffect(() => {
    if (isOpen) setRender(true);
  }, [isOpen]);

  const handleAnimationEnd = () => {
    if (!isOpen) setRender(false);
  };

  if (!render) return null;

  return (
    <div 
      className="modal-overlay" 
      onClick={onClose}
      style={{ opacity: isOpen ? 1 : 0, animation: isOpen ? 'modalFadeIn 0.3s ease forwards' : 'none', transition: 'opacity 0.3s' }}
      onTransitionEnd={handleAnimationEnd}
    >
      <div 
        className={`modal-content modal-animation-${animation}`} 
        onClick={e => e.stopPropagation()}
        style={{ transform: isOpen ? 'scale(1)' : 'scale(0.9)', transition: 'all 0.3s' }}
      >
        <div className="modal-header">
          <span className="modal-title">{title}</span>
          <button className="modal-close" onClick={onClose}>
            <X size={20} />
          </button>
        </div>
        <div className="modal-body">
          {children}
        </div>
      </div>
    </div>
  );
}
