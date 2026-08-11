import plotly.graph_objects as go
import pandas as pd
from typing import Optional

def plot_forecast(
    historical_df: pd.DataFrame, 
    forecast_df: pd.DataFrame, 
    date_col: str = 'ds', 
    target_col: str = 'y',
    pred_col: str = 'yhat',
    lower_col: str = 'yhat_lower',
    upper_col: str = 'yhat_upper',
    title: str = "Forecast"
) -> go.Figure:
    """Generate a Plotly chart showing historical data, forecast, and confidence intervals."""
    
    fig = go.Figure()
    
    # Historical Data
    fig.add_trace(go.Scatter(
        x=historical_df[date_col],
        y=historical_df[target_col],
        mode='lines+markers',
        name='Historical Data',
        line=dict(color='#1f77b4', width=2),
        marker=dict(size=4)
    ))
    
    # Forecast Data
    if not forecast_df.empty:
        fig.add_trace(go.Scatter(
            x=forecast_df[date_col],
            y=forecast_df[pred_col],
            mode='lines',
            name='Forecast',
            line=dict(color='#ff7f0e', width=3, dash='dash')
        ))
        
        # Confidence Intervals
        if lower_col in forecast_df.columns and upper_col in forecast_df.columns:
            fig.add_trace(go.Scatter(
                x=pd.concat([forecast_df[date_col], forecast_df[date_col][::-1]]),
                y=pd.concat([forecast_df[upper_col], forecast_df[lower_col][::-1]]),
                fill='toself',
                fillcolor='rgba(255, 127, 14, 0.2)',
                line=dict(color='rgba(255,255,255,0)'),
                hoverinfo="skip",
                showlegend=True,
                name='Confidence Interval'
            ))
            
    fig.update_layout(
        title=title,
        xaxis_title="Date",
        yaxis_title="Value",
        template="plotly_white",
        hovermode="x unified",
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1)
    )
    
    return fig
