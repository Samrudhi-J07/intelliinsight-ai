import uuid
from datetime import datetime
from sqlalchemy import Column, String, Text, Boolean, DateTime, ForeignKey, JSON
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship

from app.db.base_class import Base

class Dashboard(Base):
    """
    Dashboard model for customized user reporting views.
    """
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    name = Column(String, nullable=False)
    description = Column(Text, nullable=True)
    
    user_id = Column(UUID(as_uuid=True), ForeignKey("user.id"), nullable=False)
    dataset_id = Column(UUID(as_uuid=True), ForeignKey("dataset.id"), nullable=False)
    
    configuration = Column(JSON, nullable=False)  # Chart config
    is_default = Column(Boolean, default=False)
    is_shared = Column(Boolean, default=False)
    
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    user = relationship("User", backref="dashboards")
    dataset = relationship("Dataset", backref="dashboards")
