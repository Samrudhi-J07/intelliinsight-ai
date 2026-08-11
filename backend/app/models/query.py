import uuid
from datetime import datetime
from sqlalchemy import Column, String, Text, Boolean, DateTime, Float, ForeignKey, JSON
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship

from app.db.base_class import Base

class Query(Base):
    """
    Query model to track natural language queries and their SQL translations.
    """
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id = Column(UUID(as_uuid=True), ForeignKey("user.id"), nullable=False)
    dataset_id = Column(UUID(as_uuid=True), ForeignKey("dataset.id"), nullable=False)
    
    natural_language_query = Column(Text, nullable=False)
    sql_query = Column(Text, nullable=False)
    result_data = Column(JSON, nullable=True)
    
    execution_time = Column(Float, default=0.0)
    executed_at = Column(DateTime, default=datetime.utcnow)
    is_successful = Column(Boolean, default=True)
    error_message = Column(Text, nullable=True)

    # Relationships
    user = relationship("User", backref="queries")
    dataset = relationship("Dataset", backref="queries")
