from fastapi import APIRouter
from pydantic import BaseModel
import json

from app.models.simulation import Scenario
from ml.what_if_simulation import SimulationEngine

router = APIRouter()

from typing import Optional

class SimulationRequest(BaseModel):
    scenario: Scenario
    dataset: Optional[str] = None

class SimulationAPIResponse(BaseModel):
    result: dict
    plotly_json: str

@router.post("/api/simulation/run", response_model=SimulationAPIResponse)
async def run_simulation(request: SimulationRequest):
    from app.main import get_loaded_datasets
    dfs = get_loaded_datasets()
    
    if request.dataset and request.dataset in dfs:
        df = dfs[request.dataset]
    else:
        df = list(dfs.values())[0] if dfs else None
        
    engine = SimulationEngine(df)
    
    # Run the monte carlo simulation
    result = engine.run_simulation(request.scenario)
    
    # Generate visualization
    fig = engine.visualize_distributions(result)
    
    return SimulationAPIResponse(
        result=result.model_dump(),
        plotly_json=fig.to_json()
    )
