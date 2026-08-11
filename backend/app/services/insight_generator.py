import logging
import json
from typing import Dict, List, Any
import pandas as pd
import numpy as np

# Adjust imports based on the directory structure
try:
    from app.services.anomaly_detector import AnomalyDetector
    from app.services.recommendation_engine import RecommendationEngine
except ImportError:
    from anomaly_detector import AnomalyDetector
    from recommendation_engine import RecommendationEngine

logger = logging.getLogger(__name__)

class InsightGenerator:
    """
    Main class for generating comprehensive business insights, detecting trends,
    and compiling executive summaries.
    """
    
    def __init__(self, df: pd.DataFrame):
        self.df = df
        self.anomaly_detector = AnomalyDetector(self.df)
        self.recommendation_engine = RecommendationEngine(self.df)
        self.insights = {}
        self.recommendations = []
        
    def _detect_trends(self) -> Dict[str, Any]:
        """Detect upward/downward trends and calculate percentage changes."""
        trends = {}
        numeric_cols = self.df.select_dtypes(include=[np.number]).columns
        
        for col in numeric_cols:
            series = self.df[col].dropna()
            if len(series) < 2:
                continue
                
            start_val = series.iloc[0]
            end_val = series.iloc[-1]
            
            # Avoid division by zero
            if start_val == 0:
                pct_change = 0.0
            else:
                pct_change = ((end_val - start_val) / start_val) * 100
                
            trend_direction = "upward" if pct_change > 0 else "downward" if pct_change < 0 else "flat"
            
            trends[col] = {
                'start_value': float(start_val),
                'end_value': float(end_val),
                'percentage_change': float(pct_change),
                'direction': trend_direction
            }
        return trends
        
    def _recognize_patterns(self) -> Dict[str, Any]:
        """Identify correlations and basic seasonality."""
        patterns = {}
        
        # 1. Correlations
        numeric_df = self.df.select_dtypes(include=[np.number])
        if not numeric_df.empty:
            corr_matrix = numeric_df.corr().abs()
            # Get highly correlated pairs
            high_corr = []
            for i in range(len(corr_matrix.columns)):
                for j in range(i+1, len(corr_matrix.columns)):
                    if corr_matrix.iloc[i, j] > 0.7:
                        high_corr.append({
                            'var1': corr_matrix.columns[i],
                            'var2': corr_matrix.columns[j],
                            'correlation': float(corr_matrix.iloc[i, j])
                        })
            patterns['high_correlations'] = high_corr
            
        # 2. Seasonality (Basic heuristic: if datetime exists)
        date_cols = self.df.select_dtypes(include=['datetime64']).columns
        if not date_cols.empty and 'sales' in self.df.columns:
            date_col = date_cols[0]
            # Try to see if sales are higher on specific days of week
            if hasattr(self.df[date_col].dt, 'dayofweek'):
                day_sales = self.df.groupby(self.df[date_col].dt.dayofweek)['sales'].mean()
                best_day = day_sales.idxmax()
                day_names = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday']
                patterns['seasonality'] = f"Highest average sales typically occur on {day_names[best_day]}s."
                
        return patterns
        
    def _generate_business_insights(self) -> List[str]:
        """Generate natural language insights for sales, customers, and operations."""
        insights_text = []
        
        # Sales Insights
        if 'sales' in self.df.columns:
            total_sales = self.df['sales'].sum()
            insights_text.append(f"Total overall sales volume reached ${total_sales:,.2f}.")
            
        # Customer Insights
        if 'customer' in self.df.columns and 'sales' in self.df.columns:
            top_customer_type = self.df.groupby('customer')['sales'].sum().idxmax()
            insights_text.append(f"The '{top_customer_type}' segment is the primary driver of revenue.")
            
        # Product Insights
        if 'product' in self.df.columns and 'sales' in self.df.columns:
            top_product = self.df.groupby('product')['sales'].sum().idxmax()
            insights_text.append(f"'{top_product}' is currently the best-performing product in the portfolio.")
            
        return insights_text

    def generate_all_insights(self) -> Dict[str, Any]:
        """Run all generation methods and compile the results."""
        try:
            self.insights = {
                'trends': self._detect_trends(),
                'anomalies': self.anomaly_detector.analyze_all(),
                'patterns': self._recognize_patterns(),
                'business_insights': self._generate_business_insights()
            }
            return self.insights
        except Exception as e:
            logger.error(f"Failed to generate all insights: {e}")
            return {"error": str(e)}
            
    def get_recommendations(self) -> List[Dict[str, str]]:
        """Fetch recommendations from the recommendation engine."""
        self.recommendations = self.recommendation_engine.get_all_recommendations()
        return self.recommendations
        
    def get_executive_summary(self) -> Dict[str, Any]:
        """Compile a one-page business summary."""
        # Ensure insights are generated
        if not self.insights:
            self.generate_all_insights()
        if not self.recommendations:
            self.get_recommendations()
            
        # Identify KPIs (up to 5 numeric columns)
        kpis = {}
        if 'trends' in self.insights:
            for col, data in list(self.insights['trends'].items())[:5]:
                kpis[col] = f"{data['direction'].title()} ({data['percentage_change']:+.1f}%)"
                
        # Identify Risks (from anomalies or drops)
        risks = []
        if 'anomalies' in self.insights:
            for col, data in self.insights['anomalies'].items():
                if data.get('sudden_changes', {}).get('drops'):
                    risks.append(f"Significant drops detected in '{col}'.")
                if data.get('iqr_outliers'):
                    risks.append(f"High volatility/outliers present in '{col}'.")
                    
        # Business Health Score (0-100)
        health_score = 75  # Base score
        if 'sales' in self.insights.get('trends', {}):
            if self.insights['trends']['sales']['direction'] == 'upward':
                health_score += 15
            else:
                health_score -= 15
                
        # Deduct for risks
        health_score -= (len(risks) * 5)
        health_score = max(0, min(100, health_score)) # clamp 0-100

        return {
            'top_kpis': kpis,
            'key_risks': list(set(risks))[:3],
            'top_recommendations': [r['recommendation'] for r in self.recommendations[:3]],
            'business_health_score': health_score
        }

    def generate_report(self, format: str = 'text') -> str:
        """Generate a formatted report. Currently supports 'text' or 'json'."""
        summary = self.get_executive_summary()
        
        if format == 'json':
            return json.dumps({
                'executive_summary': summary,
                'detailed_insights': self.insights,
                'all_recommendations': self.recommendations
            }, indent=2)
            
        # Default Text Format
        report = []
        report.append("=" * 60)
        report.append(" " * 15 + "EXECUTIVE INSIGHT REPORT")
        report.append("=" * 60 + "\n")
        
        report.append(f"BUSINESS HEALTH SCORE: {summary['business_health_score']}/100\n")
        
        report.append("--- TOP KPIs ---")
        for kpi, trend in summary['top_kpis'].items():
            report.append(f"- {kpi.title()}: {trend}")
            
        report.append("\n--- KEY RISKS ---")
        for risk in summary['key_risks']:
            report.append(f"- {risk}")
        if not summary['key_risks']:
            report.append("- No significant risks detected.")
            
        report.append("\n--- TOP RECOMMENDATIONS ---")
        for rec in summary['top_recommendations']:
            report.append(f"- {rec}")
            
        report.append("\n" + "=" * 60)
        report.append("DETAILED BUSINESS INSIGHTS")
        report.append("=" * 60)
        for insight in self.insights.get('business_insights', []):
            report.append(f"- {insight}")
            
        if self.insights.get('patterns', {}).get('seasonality'):
            report.append(f"- {self.insights['patterns']['seasonality']}")
            
        return "\n".join(report)
