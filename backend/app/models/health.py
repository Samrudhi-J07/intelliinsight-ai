from pydantic import BaseModel, Field
from typing import Dict, List

class CategoryScore(BaseModel):
    name: str
    score: float = Field(..., ge=0, le=100)
    weight: float
    metrics: Dict[str, float] = Field(..., description="Individual metric scores (0-100) inside this category")
    trend: str = Field(..., description="Up, Down, Flat")

class HealthScore(BaseModel):
    overall_score: float = Field(..., ge=0, le=100)
    categories: List[CategoryScore]
    historical_trend: List[float] = Field(default_factory=list, description="Previous overall scores for trend analysis")
    alerts: List[str] = Field(default_factory=list, description="Critical warnings if a category is too low")
    timestamp: str
