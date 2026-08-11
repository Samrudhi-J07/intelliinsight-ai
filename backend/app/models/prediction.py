import uuid
from datetime import datetime
from sqlalchemy import Column, String, Float, Boolean, DateTime, ForeignKey, JSON
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship

from app.db.base_class import Base

class Prediction(Base):
    """
    Prediction model for forecasting and ML outputs.
    """
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    dataset_id = Column(UUID(as_uuid=True), ForeignKey("dataset.id"), nullable=False)
    
    target_column = Column(String, nullable=False)
    algorithm = Column(String, nullable=False)  # 'prophet', 'xgboost', 'arima'
    forecast_data = Column(JSON, nullable=False)
    
    created_at = Column(DateTime, default=datetime.utcnow)
    accuracy_score = Column(Float, default=0.0)
    confidence_interval_lower = Column(Float, nullable=True)
    confidence_interval_upper = Column(Float, nullable=True)
    is_active = Column(Boolean, default=True)

    # Relationships
    dataset = relationship("Dataset", backref="predictions")
