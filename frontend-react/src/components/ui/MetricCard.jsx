import React, { useState, useEffect } from 'react';
import Card from './Card';

/**
 * Enterprise Metric Card Component
 * 
 * @param {string} title - The metric title
 * @param {number|string} value - The numerical value to count up to (or string to just render)
 * @param {React.ReactNode} icon - Icon component
 * @param {string} prefix - Optional prefix for the value (e.g. '$')
 * @param {string} suffix - Optional suffix for the value (e.g. '%')
 * @param {string} change - String indicating change (e.g. '+12.5%')
 * @param {string} color - Border color (hex/var)
 * @param {boolean} animate - Whether to animate the value on mount
 */
const MetricCard = ({
  title,
  value,
  icon,
  prefix = '',
  suffix = '',
  change,
  color = 'var(--primary-blue-900)',
  animate = true,
  className = ''
}) => {
  const [displayValue, setDisplayValue] = useState(animate && typeof value === 'number' ? 0 : value);

  useEffect(() => {
    if (!animate || typeof value !== 'number') return;
    
    const duration = 1500; // 1.5s
    const steps = 60;
    const stepTime = Math.abs(Math.floor(duration / steps));
    let current = 0;
    const increment = value / steps;
    
    const timer = setInterval(() => {
      current += increment;
      if (current >= value) {
        setDisplayValue(value);
        clearInterval(timer);
      } else {
        setDisplayValue(current);
      }
    }, stepTime);
    
    return () => clearInterval(timer);
  }, [value, animate]);

  const isPositiveChange = change && change.includes('+');
  const changeColor = isPositiveChange ? 'var(--success)' : (change && change.includes('-') ? 'var(--danger)' : 'var(--text-secondary)');

  // Format value properly if it's a number
  const formattedValue = typeof displayValue === 'number' 
    ? displayValue.toLocaleString(undefined, { maximumFractionDigits: 1 })
    : displayValue;

  return (
    <Card 
      variant="default" 
      className={`metric-card ${className}`} 
      style={{ borderLeft: `4px solid ${color}` }}
    >
      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
        <span style={{ fontSize: '14px', color: 'var(--text-secondary)', fontWeight: 500 }}>{title}</span>
        <span style={{ fontSize: '24px' }}>{icon}</span>
      </div>
      <div style={{ 
        fontSize: '28px', 
        fontWeight: 700, 
        color: 'var(--text-primary)', 
        margin: '8px 0',
        animation: animate ? 'fadeInUp 0.6s ease-out' : 'none' 
      }}>
        {prefix}{formattedValue}{suffix}
      </div>
      {change && (
        <div style={{ color: changeColor, fontWeight: 600, fontSize: '14px' }}>
          {change}
        </div>
      )}
    </Card>
  );
};

export default MetricCard;
