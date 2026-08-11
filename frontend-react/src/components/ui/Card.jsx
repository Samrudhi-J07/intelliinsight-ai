import React from 'react';

/**
 * Enterprise Card Component
 * 
 * @param {string} variant - glass | gradient | default
 * @param {boolean} hoverLift - Adds hover elevation
 * @param {string} className - Additional CSS classes
 */
const Card = ({
  children,
  variant = 'glass',
  hoverLift = true,
  className = '',
  ...props
}) => {
  let baseClass = 'glass-card';
  
  if (variant === 'gradient') {
    baseClass = 'gradient-card';
  } else if (variant === 'default') {
    // If not glass or gradient, just a generic styled div
    baseClass = ''; 
  }

  const hoverClass = hoverLift ? 'hover-lift' : '';

  return (
    <div
      className={`${baseClass} ${hoverClass} ${className} animate-fade-in`}
      style={variant === 'default' ? {
        background: 'var(--bg-secondary)',
        border: '1px solid var(--glass-border)',
        borderRadius: '16px',
        padding: '24px',
        boxShadow: '0 4px 20px rgba(0, 0, 0, 0.06)'
      } : {}}
      {...props}
    >
      {children}
    </div>
  );
};

export default Card;
