from pydantic import BaseModel, Field
from enum import Enum
from typing import List, Optional

class RecommendationCategory(str, Enum):
    INVENTORY = "Inventory Management"
    MARKETING = "Marketing Strategy"
    PRICING = "Pricing Optimization"
    REGIONAL = "Regional Strategy"
    PRODUCT = "Product Strategy"
    FINANCIAL = "Financial Strategy"
    CUSTOMER = "Customer Strategy"
    OPERATIONAL = "Operational Strategy"

class RecommendationPriority(str, Enum):
    URGENT = "Urgent"
    HIGH = "High Priority"
    MEDIUM = "Medium Priority"
    LOW = "Low Priority"
    OPPORTUNISTIC = "Opportunistic"
    STRATEGIC = "Strategic"

class ImpactScore(BaseModel):
    revenue_impact: float = Field(default=0.0, description="Estimated revenue increase in USD")
    cost_impact: float = Field(default=0.0, description="Estimated cost savings in USD")
    customer_impact: float = Field(default=0.0, description="Score 1-10 for customer satisfaction impact")
    risk_impact: float = Field(default=0.0, description="Score 1-10 for risk reduction")
    efficiency_impact: float = Field(default=0.0, description="Estimated hours saved")
    confidence_score: float = Field(default=0.0, description="ML confidence score 0.0 - 1.0")
    composite_score: float = Field(default=0.0, description="Calculated overall score for sorting")

class ImplementationStep(BaseModel):
    step_number: int
    action: str
    resources_needed: List[str]
    estimated_time: str

class Recommendation(BaseModel):
    id: str
    title: str
    description: str
    category: RecommendationCategory
    priority: RecommendationPriority
    impact: ImpactScore
    implementation_steps: List[ImplementationStep]
    status: str = Field(default="Pending", description="Pending, Accepted, Rejected, Implemented")
    expected_outcomes: List[str]
    risk_factors: List[str]
