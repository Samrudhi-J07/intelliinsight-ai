from sqlalchemy import Column, Integer, String, Boolean, ForeignKey, DateTime, JSON, Text
from sqlalchemy.orm import relationship
from datetime import datetime
from .database import Base

class Role(Base):
    __tablename__ = "roles"
    
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, unique=True, index=True) # e.g., Admin, Manager, Viewer
    description = Column(String)
    
    users = relationship("User", back_populates="role")

class User(Base):
    __tablename__ = "users"
    
    id = Column(Integer, primary_key=True, index=True)
    email = Column(String, unique=True, index=True, nullable=False)
    hashed_password = Column(String, nullable=False)
    full_name = Column(String)
    is_active = Column(Boolean, default=True)
    role_id = Column(Integer, ForeignKey("roles.id"))
    created_at = Column(DateTime, default=datetime.utcnow)
    
    role = relationship("Role", back_populates="users")

class AuditLogEntry(Base):
    __tablename__ = "audit_logs"
    
    id = Column(Integer, primary_key=True, index=True)
    timestamp = Column(DateTime, default=datetime.utcnow, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=True)
    user_email = Column(String, index=True, nullable=True)
    user_role = Column(String, nullable=True)
    ip_address = Column(String, nullable=True)
    user_agent = Column(Text, nullable=True)
    session_id = Column(String, index=True, nullable=True)
    
    event_type = Column(String, index=True, nullable=False)
    event_severity = Column(String, default="info")
    action = Column(String, nullable=True)  # Detailed action description
    
    resource_type = Column(String, nullable=True)
    resource_id = Column(String, nullable=True)
    resource_name = Column(String, nullable=True)
    
    event_details = Column(JSON, nullable=True)
    changes_made = Column(JSON, nullable=True)
    
    status = Column(String, default="success")
    error_message = Column(Text, nullable=True)
    duration_ms = Column(Integer, nullable=True)
    
    # Tamper-evident cryptographic signature
    signature = Column(Text, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)

class Dataset(Base):
    __tablename__ = "datasets"
    
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, index=True)
    original_filename = Column(String, nullable=True)
    file_path = Column(String)
    file_size_bytes = Column(Integer, nullable=True)
    file_hash = Column(String, nullable=True) # SHA-256
    file_type = Column(String, nullable=True)
    
    row_count = Column(Integer, nullable=True)
    column_count = Column(Integer, nullable=True)
    data_quality_score = Column(Integer, nullable=True)
    
    status = Column(String) # e.g. UPLOADED, PROCESSING, READY, FAILED
    
    version = Column(Integer, default=1)
    previous_version_id = Column(Integer, ForeignKey("datasets.id"), nullable=True)
    change_summary = Column(Text, nullable=True)
    
    created_at = Column(DateTime, default=datetime.utcnow)
    
    # Relationships
    previous_version = relationship("Dataset", remote_side=[id], backref="next_versions")

