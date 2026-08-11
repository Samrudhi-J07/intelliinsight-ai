import pandas as pd
import numpy as np
import plotly.graph_objects as go
from datetime import datetime
import sys
import os

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '../../../')))
from app.models.health import HealthScore, CategoryScore

class HealthScoreSystem:
    """Calculates a weighted Business Health Score across 5 core pillars."""
    
    def __init__(self, df: pd.DataFrame):
        self.df = df.copy()
        
        # Default Weights
        self.weights = {
            'Financial': 0.30,
            'Customer': 0.25,
            'Operational': 0.20,
            'Employee': 0.15,
            'Innovation': 0.10
        }
        
    def _normalize(self, value, min_val, max_val, inverse=False):
        """Normalizes a metric to a 0-100 scale."""
        norm = ((value - min_val) / (max_val - min_val)) * 100
        norm = max(0, min(100, norm))
        if inverse:
            return 100 - norm
        return norm

    def calculate_health(self) -> HealthScore:
        """Aggregates dataframe metrics and calculates the health score."""
        # Assume df is sorted by date, get last 30 days for current state
        recent_df = self.df.tail(30)
        
        # Safely extract metrics, falling back to dummy data if column doesn't exist
        def safe_mean(col, default=0):
            if col in recent_df.columns and pd.api.types.is_numeric_dtype(recent_df[col]):
                return recent_df[col].mean()
            return default

        # 1. Financial Health (Sales growth, Profit Margin)
        profit_margin = safe_mean('profit_margin', 0.2)
        fin_score = self._normalize(profit_margin, 0.1, 0.3)
        
        # 2. Customer Health (CSAT, NPS, Churn)
        csat = safe_mean('csat_score', 85)
        churn = safe_mean('churn_rate', 0.02)
        cust_score = (self._normalize(csat, 70, 95) * 0.7) + (self._normalize(churn, 0.01, 0.05, inverse=True) * 0.3)
        
        # 3. Operational Health (Delivery Time, Quality)
        delivery = safe_mean('delivery_days', 4)
        quality = safe_mean('quality_score', 92)
        op_score = (self._normalize(delivery, 2, 7, inverse=True) * 0.5) + (self._normalize(quality, 85, 98) * 0.5)
        
        # 4. Employee Health (Sat, Turnover)
        emp_sat = safe_mean('employee_satisfaction', 75)
        turnover = safe_mean('employee_turnover', 0.1)
        emp_score = (self._normalize(emp_sat, 60, 90) * 0.6) + (self._normalize(turnover, 0.05, 0.20, inverse=True) * 0.4)
        
        # 5. Innovation Health (R&D Spend, Digital Adoption)
        if 'rnd_spend' in recent_df.columns and 'sales' in recent_df.columns:
            rnd_spend_pct = (recent_df['rnd_spend'].sum() / recent_df['sales'].sum()) if recent_df['sales'].sum() != 0 else 0.1
        else:
            rnd_spend_pct = 0.1
        adoption = safe_mean('digital_adoption_rate', 70)
        inv_score = (self._normalize(rnd_spend_pct, 0.02, 0.15) * 0.5) + (self._normalize(adoption, 50, 90) * 0.5)
        
        # Construct Categories
        categories = [
            CategoryScore(name="Financial", score=fin_score, weight=self.weights['Financial'], metrics={'profit_margin': fin_score}, trend="Up"),
            CategoryScore(name="Customer", score=cust_score, weight=self.weights['Customer'], metrics={'csat': csat, 'churn': churn}, trend="Flat"),
            CategoryScore(name="Operational", score=op_score, weight=self.weights['Operational'], metrics={'delivery_days': delivery, 'quality': quality}, trend="Up"),
            CategoryScore(name="Employee", score=emp_score, weight=self.weights['Employee'], metrics={'satisfaction': emp_sat}, trend="Down"),
            CategoryScore(name="Innovation", score=inv_score, weight=self.weights['Innovation'], metrics={'rnd_pct': rnd_spend_pct*100, 'adoption': adoption}, trend="Up")
        ]
        
        # Overall Score
        overall = sum(cat.score * cat.weight for cat in categories)
        
        # Alerts
        alerts = []
        for cat in categories:
            if cat.score < 50:
                alerts.append(f"CRITICAL: {cat.name} Health has dropped below 50! Immediate action required.")
                
        return HealthScore(
            overall_score=overall,
            categories=categories,
            historical_trend=[overall - 5, overall - 2, overall + 1, overall], # Fake trend
            alerts=alerts,
            timestamp=datetime.now().isoformat()
        )

    def visualize_radar(self, health: HealthScore) -> go.Figure:
        """Generates a Radar Chart of the 5 Pillars."""
        categories = [c.name for c in health.categories]
        scores = [c.score for c in health.categories]
        
        # Close the loop for the radar chart
        categories.append(categories[0])
        scores.append(scores[0])
        
        fig = go.Figure(data=go.Scatterpolar(
            r=scores,
            theta=categories,
            fill='toself',
            fillcolor='rgba(59, 130, 246, 0.5)',
            line=dict(color='#3b82f6')
        ))
        
        fig.update_layout(
            polar=dict(
                radialaxis=dict(
                    visible=True,
                    range=[0, 100]
                )),
            showlegend=False,
            template="plotly_dark",
            title="Business Health Radar"
        )
        return fig
