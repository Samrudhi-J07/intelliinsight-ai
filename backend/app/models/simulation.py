from pydantic import BaseModel, Field
from typing import Dict, List, Optional, Any

class Scenario(BaseModel):
    name: str = Field(..., description="Name of the scenario")
    variables: Dict[str, float] = Field(..., description="Variables to modify and their multiplier (e.g. {'price': 1.10})")
    impact_metrics: List[str] = Field(..., description="Metrics to track impact on (e.g. ['revenue', 'profit'])")
    iterations: int = Field(default=1000, description="Monte Carlo simulation iterations")
    
class SimulationInsights(BaseModel):
    best_case: Dict[str, float]
    worst_case: Dict[str, float]
    expected_case: Dict[str, float]
    risk_assessment: str

class SimulationResult(BaseModel):
    scenario_name: str
    metrics: Dict[str, Any] = Field(..., description="Raw output metrics for visualization (distributions)")
    insights: SimulationInsights
    confidence_interval: float = Field(default=0.95)
