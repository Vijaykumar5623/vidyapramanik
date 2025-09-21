"""
Institution model for VidyaPramanik
"""

from sqlalchemy import Column, String, DateTime, Text, Boolean, Integer
from sqlalchemy.dialects.postgresql import UUID, JSONB
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
import uuid
from core.database import Base


class Institution(Base):
    """Institution model"""
    
    __tablename__ = "institutions"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    
    # Institution identification
    institution_code = Column(String(50), unique=True, index=True, nullable=False)
    name = Column(String(255), nullable=False)
    
    # Contact information
    email = Column(String(255), nullable=True)
    phone = Column(String(20), nullable=True)
    address = Column(Text, nullable=True)
    
    # Institution details
    type = Column(String(50), nullable=True)  # university, college, school, etc.
    accreditation = Column(String(100), nullable=True)
    
    # Blockchain integration
    wallet_address = Column(String(42), nullable=True)  # Ethereum address
    is_verified = Column(Boolean, default=False)
    
    # API access
    api_key = Column(String(64), unique=True, nullable=True)
    is_active = Column(Boolean, default=True)
    
    # Statistics
    total_certificates = Column(Integer, default=0)
    verified_certificates = Column(Integer, default=0)
    
    # Additional metadata
    metadata = Column(JSONB, nullable=True)
    
    # Timestamps
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    # Relationships
    certificates = relationship("Certificate", back_populates="institution")
    
    def __repr__(self):
        return f"<Institution(code={self.institution_code}, name={self.name})>"
