import React from 'react';

/**
 * Enterprise Button Component
 * 
 * @param {string} variant - primary | secondary | glass | gradient | outline | fab
 * @param {string} size - sm | md | lg | xl
 * @param {boolean} isLoading - Shows spinner and disables button
 * @param {boolean} disabled - Disables button
 * @param {React.ReactNode} icon - Optional icon to render alongside text
 * @param {string} className - Additional CSS classes
 */
const Button = ({
  children,
  variant = 'primary',
  size = 'md',
  isLoading = false,
  disabled = false,
  icon = null,
  className = '',
  onClick,
  ...props
}) => {
  const baseClasses = 'btn';
  const variantClass = `btn-${variant}`;
  const sizeClass = variant === 'fab' ? '' : `btn-${size}`;
  
  // Custom disabled state that respects the enterprise look
  const disabledStyle = disabled || isLoading ? { opacity: 0.6, cursor: 'not-allowed', pointerEvents: 'none' } : {};

  return (
    <button
      className={`${baseClasses} ${variantClass} ${sizeClass} ${className}`}
      onClick={onClick}
      disabled={disabled || isLoading}
      style={disabledStyle}
      {...props}
    >
      {isLoading ? (
        <svg
          className="animate-spin"
          width="20"
          height="20"
          viewBox="0 0 24 24"
          fill="none"
          xmlns="http://www.w3.org/2000/svg"
        >
          <circle className="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" strokeWidth="4"></circle>
          <path
            className="opacity-75"
            fill="currentColor"
            d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4zm2 5.291A7.962 7.962 0 014 12H0c0 3.042 1.135 5.824 3 7.938l3-2.647z"
          ></path>
        </svg>
      ) : icon ? (
        <span style={{ display: 'flex', alignItems: 'center' }}>{icon}</span>
      ) : null}
      
      {variant !== 'fab' && children}
    </button>
  );
};

export default Button;
