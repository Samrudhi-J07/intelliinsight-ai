import uuid
from datetime import datetime
from sqlalchemy import Column, String, Text, Boolean, DateTime, Float, ForeignKey, JSON
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship

from app.db.base_class import Base

class Insight(Base):
    """
    Insight model for automatically generated data insights.
    """
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    dataset_id = Column(UUID(as_uuid=True), ForeignKey("dataset.id"), nullable=False)
    
    type = Column(String, nullable=False)  # 'anomaly', 'trend', 'recommendation', 'alert'
    title = Column(String, nullable=False)
    description = Column(Text, nullable=False)
    severity = Column(String, nullable=False)  # 'low', 'medium', 'high', 'critical'
    
    confidence_score = Column(Float, default=0.0)
    is_resolved = Column(Boolean, default=False)
    resolved_at = Column(DateTime, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    metadata_ = Column("metadata", JSON, nullable=True)  # Using metadata_ to avoid conflict with SQLAlchemy Base.metadata

    # Relationships
    dataset = relationship("Dataset", backref="insights")
