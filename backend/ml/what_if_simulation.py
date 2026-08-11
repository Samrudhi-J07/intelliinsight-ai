import pandas as pd
import numpy as np
import plotly.graph_objects as go
from scipy import stats
from typing import Dict, List, Any
import sys
import os

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '../../../')))
from app.models.simulation import Scenario, SimulationResult, SimulationInsights

class SimulationEngine:
    """Monte Carlo Simulation Engine for Business What-If Scenarios."""
    
    def __init__(self, df: pd.DataFrame):
        self.df = df.copy()
        
    def run_simulation(self, scenario: Scenario) -> SimulationResult:
        """Runs a Monte Carlo simulation for the given scenario."""
        # 1. Base Metrics
        # Determine sales column
        sales_col = next((col for col in ['sales', 'Sales', 'revenue', 'Revenue'] if col in self.df.columns), None)
        if sales_col:
            base_revenue = self.df[sales_col].mean() * 30
        else:
            # Fallback to sum of first numeric column or default to 10000
            numeric_cols = self.df.select_dtypes(include=[np.number]).columns
            base_revenue = self.df[numeric_cols[0]].mean() * 30 if len(numeric_cols) > 0 else 10000.0

        # Determine profit margin column
        pm_col = next((col for col in ['profit_margin', 'Profit Margin', 'margin'] if col in self.df.columns), None)
        base_profit_margin = self.df[pm_col].mean() if pm_col else 0.2
        
        # Determine base profit
        profit_col = next((col for col in ['profit', 'Profit'] if col in self.df.columns), None)
        if profit_col:
            base_profit = self.df[profit_col].mean() * 30
        else:
            base_profit = base_revenue * base_profit_margin
        
        # 2. Extract Scenario Variables (e.g. price multiplier)
        price_multiplier = scenario.variables.get('price', 1.0)
        marketing_multiplier = scenario.variables.get('marketing', 1.0)
        
        # 3. Vectorized Monte Carlo Iterations
        iterations = scenario.iterations
        
        # Pre-generate all random variables using numpy vectorization for massive speedup
        elasticity = np.random.normal(-1.2, 0.2, iterations)
        marketing_roi = np.random.normal(2.5, 0.5, iterations)
        market_noise = np.random.normal(1.0, 0.05, iterations)
        
        demand_change = (price_multiplier - 1.0) * elasticity
        marketing_lift = (marketing_multiplier - 1.0) * marketing_roi
        
        new_demand = 1.0 + demand_change + marketing_lift
        
        rev_array = base_revenue * price_multiplier * new_demand * market_noise
        prof_array = rev_array * (base_profit_margin + (price_multiplier - 1.0) * 0.5)
        
        # 4. Calculate Distributions and Confidence Intervals
        confidence = 0.95
        alpha = 1.0 - confidence
        
        insights = SimulationInsights(
            best_case={
                'revenue': float(np.percentile(rev_array, 100 - (alpha/2)*100)),
                'profit': float(np.percentile(prof_array, 100 - (alpha/2)*100))
            },
            worst_case={
                'revenue': float(np.percentile(rev_array, (alpha/2)*100)),
                'profit': float(np.percentile(prof_array, (alpha/2)*100))
            },
            expected_case={
                'revenue': float(np.mean(rev_array)),
                'profit': float(np.mean(prof_array))
            },
            risk_assessment="High variance detected in profit outcomes due to price elasticity uncertainty." if np.std(prof_array) > base_profit * 0.1 else "Stable projection."
        )
        
        # Downsample distributions for JSON payload and visualization to prevent crashing on massive iterations
        max_samples = 5000
        if len(rev_array) > max_samples:
            indices = np.random.choice(len(rev_array), max_samples, replace=False)
            rev_sample = rev_array[indices]
            prof_sample = prof_array[indices]
        else:
            rev_sample = rev_array
            prof_sample = prof_array
            
        return SimulationResult(
            scenario_name=scenario.name,
            metrics={
                'revenue_distribution': rev_sample.tolist(),
                'profit_distribution': prof_sample.tolist(),
                'base_revenue': base_revenue,
                'base_profit': base_profit
            },
            insights=insights,
            confidence_interval=confidence
        )

    def visualize_distributions(self, result: SimulationResult) -> go.Figure:
        """Plots the Probability Density Functions (Bell Curves) of the simulation."""
        fig = go.Figure()
        
        rev_dist = result.metrics['revenue_distribution']
        base_rev = result.metrics['base_revenue']
        
        fig.add_trace(go.Histogram(
            x=rev_dist,
            histnorm='probability density',
            name='Simulated Revenue',
            marker_color='#3b82f6',
            opacity=0.7,
            nbinsx=50
        ))
        
        # Add Base Revenue line
        fig.add_vline(x=base_rev, line_dash="dash", line_color="white", annotation_text="Current Baseline")
        # Add Expected Revenue line
        fig.add_vline(x=result.insights.expected_case['revenue'], line_dash="solid", line_color="#22c55e", annotation_text="Expected")
        
        fig.update_layout(
            title=f"Monte Carlo Simulation: {result.scenario_name} ({len(rev_dist)} Iterations)",
            xaxis_title="Projected Revenue ($)",
            yaxis_title="Probability Density",
            template="plotly_dark",
            barmode='overlay'
        )
        
        return fig
