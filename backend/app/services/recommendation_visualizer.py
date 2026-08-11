import plotly.graph_objects as go
import plotly.express as px
import pandas as pd
from typing import List

# Assume we can import the models locally inside functions to avoid circular deps if needed

def generate_impact_matrix(recommendations: List[dict]) -> go.Figure:
    """Generates an Impact vs. Confidence scatter plot matrix."""
    
    if not recommendations:
        return go.Figure()
        
    df = pd.DataFrame([{
        'Title': r['title'],
        'Category': r['category'],
        'Priority': r['priority'],
        'Composite Score': r['impact']['composite_score'],
        'Confidence': r['impact']['confidence_score']
    } for r in recommendations])
    
    fig = px.scatter(
        df, 
        x='Confidence', 
        y='Composite Score', 
        color='Category',
        size='Composite Score',
        hover_data=['Title', 'Priority'],
        title="Recommendation Impact vs. Confidence Matrix",
        template="plotly_white",
        size_max=40
    )
    
    fig.update_layout(
        xaxis_title="ML Confidence Score",
        yaxis_title="Estimated Financial Impact (Composite)",
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1)
    )
    
    return fig

def generate_priority_heatmap(recommendations: List[dict]) -> go.Figure:
    """Generates a heatmap of Categories vs Priorities."""
    
    if not recommendations:
        return go.Figure()
        
    df = pd.DataFrame(recommendations)
    
    # Count occurrences
    pivot = pd.crosstab(df['category'], df['priority'])
    
    fig = px.imshow(
        pivot,
        text_auto=True,
        aspect="auto",
        title="Recommendation Priority Heatmap",
        color_continuous_scale="Blues"
    )
    
    return fig
