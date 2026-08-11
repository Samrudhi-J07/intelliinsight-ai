from fastapi import APIRouter
from pydantic import BaseModel
import pandas as pd
import json

from app.services.recommendation_engine import RecommendationEngine

router = APIRouter()

class RecommendationResponse(BaseModel):
    summary: dict
    top_recommendations: list
    all_recommendations: list
    impact_matrix_json: str
    priority_heatmap_json: str

@router.get("/api/recommendations/generate", response_model=RecommendationResponse)
async def generate_recommendations():
    # 1. Mock Data
    df = pd.DataFrame({'fake': range(100)})
    
    # 2. Run Engine
    engine = RecommendationEngine(df)
    report = engine.generate_report()
    
    # 3. Extract Plotly JSON
    impact_fig = report['visualizations']['impact_matrix']
    heatmap_fig = report['visualizations']['priority_heatmap']
    
    return RecommendationResponse(
        summary=report['summary'],
        top_recommendations=report['top_recommendations'],
        all_recommendations=report['all_recommendations'],
        impact_matrix_json=impact_fig.to_json(),
        priority_heatmap_json=heatmap_fig.to_json()
    )
