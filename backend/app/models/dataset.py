import uuid
from datetime import datetime
from sqlalchemy import Column, String, Text, Integer, Float, Boolean, DateTime, ForeignKey
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship

from app.db.base_class import Base

class Dataset(Base):
    """
    Dataset model for representing uploaded or connected data sources.
    """
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    name = Column(String, nullable=False)
    description = Column(Text, nullable=True)
    file_path = Column(String, nullable=False)
    file_type = Column(String, nullable=False)  # 'csv', 'excel', 'json'
    table_name = Column(String, nullable=True)
    
    uploaded_by_id = Column(UUID(as_uuid=True), ForeignKey("user.id"), nullable=False)
    uploaded_at = Column(DateTime, default=datetime.utcnow)
    
    row_count = Column(Integer, default=0)
    column_count = Column(Integer, default=0)
    data_quality_score = Column(Float, default=0.0)
    is_active = Column(Boolean, default=True)

    # Relationships
    uploaded_by = relationship("User", backref="datasets")
