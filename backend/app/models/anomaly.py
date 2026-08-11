from pydantic import BaseModel, Field
from enum import Enum
from typing import List, Optional, Any, Dict
from datetime import datetime

class AnomalySeverity(str, Enum):
    CRITICAL = "Critical"
    HIGH = "High"
    MEDIUM = "Medium"
    LOW = "Low"

class AnomalyCategory(str, Enum):
    SALES = "Sales Anomalies"
    CUSTOMER = "Customer Anomalies"
    FINANCIAL = "Financial Anomalies"
    OPERATIONAL = "Operational Anomalies"
    SYSTEM = "System Anomalies"

class Anomaly(BaseModel):
    id: str
    timestamp: datetime
    metric_name: str
    actual_value: float
    expected_value: Optional[float] = None
    deviation_percentage: Optional[float] = None
    severity: AnomalySeverity
    category: AnomalyCategory
    method_used: str = Field(..., description="E.g., Isolation Forest, Z-Score")
    context: Dict[str, Any] = Field(default_factory=dict)

class AnomalyAlert(BaseModel):
    alert_id: str
    anomaly_id: str
    created_at: datetime = Field(default_factory=datetime.utcnow)
    severity: AnomalySeverity
    title: str
    message: str
    recommended_actions: List[str]
    status: str = Field(default="Open", description="Open, Acknowledged, Resolved")
    channels_notified: List[str] = Field(default_factory=list)
