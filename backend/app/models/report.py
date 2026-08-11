import uuid
from datetime import datetime
from sqlalchemy import Column, String, Boolean, DateTime, ForeignKey, JSON
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship

from app.db.base_class import Base

class Report(Base):
    """
    Report model for saving generated reports.
    """
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id = Column(UUID(as_uuid=True), ForeignKey("user.id"), nullable=False)
    dataset_id = Column(UUID(as_uuid=True), ForeignKey("dataset.id"), nullable=False)
    
    name = Column(String, nullable=False)
    type = Column(String, nullable=False)  # 'executive', 'detailed', 'custom'
    content = Column(JSON, nullable=False)
    file_path = Column(String, nullable=True)
    
    is_scheduled = Column(Boolean, default=False)
    schedule_config = Column(JSON, nullable=True)
    
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    user = relationship("User", backref="reports")
    dataset = relationship("Dataset", backref="reports")
