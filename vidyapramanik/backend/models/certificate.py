"""
Certificate model for VidyaPramanik
"""

from sqlalchemy import Column, String, DateTime, Text, Boolean, ForeignKey, Integer
from sqlalchemy.dialects.postgresql import UUID, JSONB
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
import uuid
from core.database import Base


class Certificate(Base):
    """Certificate registry model"""
    
    __tablename__ = "certificates"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    
    # Certificate identification
    cert_id = Column(String(100), unique=True, index=True, nullable=False)
    cert_hash = Column(String(64), nullable=False, index=True)
    
    # Student information
    student_name = Column(String(255), nullable=False)
    roll_number = Column(String(50), nullable=True)
    course = Column(String(255), nullable=False)
    
    # Institution information
    institution_id = Column(UUID(as_uuid=True), ForeignKey("institutions.id"), nullable=False)
    institution_name = Column(String(255), nullable=False)
    
    # Certificate details
    issue_date = Column(DateTime(timezone=True), nullable=False)
    grade = Column(String(10), nullable=True)
    marks = Column(String(20), nullable=True)
    
    # Additional metadata
    metadata = Column(JSONB, nullable=True)
    
    # Status
    is_active = Column(Boolean, default=True)
    is_anchored = Column(Boolean, default=False)
    
    # Timestamps
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    # Relationships
    institution = relationship("Institution", back_populates="certificates")
    verifications = relationship("Verification", back_populates="certificate")
    blockchain_anchors = relationship("BlockchainAnchor", back_populates="certificate")
    
    def __repr__(self):
        return f"<Certificate(id={self.cert_id}, student={self.student_name}, institution={self.institution_name})>"