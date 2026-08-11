from fastapi import APIRouter
from pydantic import BaseModel
import json

from ml.health_score import HealthScoreSystem

router = APIRouter()

class HealthAPIResponse(BaseModel):
    health_score: dict
    radar_plotly_json: str

@router.get("/api/health/score", response_model=HealthAPIResponse)
async def get_health_score(dataset: str = None):
    from app.main import get_loaded_datasets
    dfs = get_loaded_datasets()
    
    if dataset and dataset in dfs:
        df = dfs[dataset]
    else:
        df = list(dfs.values())[0] if dfs else None
        
    engine = HealthScoreSystem(df)
    
    # Calculate Score
    score = engine.calculate_health()
    
    # Generate Radar Chart
    fig = engine.visualize_radar(score)
    
    return HealthAPIResponse(
        health_score=score.model_dump(),
        radar_plotly_json=fig.to_json()
    )
