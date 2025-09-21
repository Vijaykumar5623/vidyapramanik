"""
Verification model for EduBlockVerify
"""

from sqlalchemy import Column, String, DateTime, Float, Text, Boolean, ForeignKey, Integer
from sqlalchemy.dialects.postgresql import UUID, JSONB
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
import uuid
from core.database import Base


class Verification(Base):
    """Verification record model"""
    
    __tablename__ = "verifications"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    verification_id = Column(String(36), unique=True, index=True, nullable=False)
    
    # File information
    original_filename = Column(String(255), nullable=False)
    file_hash = Column(String(64), nullable=False, index=True)
    file_size = Column(Integer, nullable=False)
    file_type = Column(String(50), nullable=False)
    
    # Verification results
    status = Column(String(20), nullable=False, default="processing")  # processing, completed, failed
    authenticity_score = Column(Float, nullable=True)  # 0-100
    
    # ML Results
    ml_results = Column(JSONB, nullable=True)
    layout_score = Column(Float, nullable=True)
    photo_score = Column(Float, nullable=True)
    seal_score = Column(Float, nullable=True)
    signature_score = Column(Float, nullable=True)
    
    # Blockchain Results
    blockchain_verified = Column(Boolean, default=False)
    blockchain_tx_hash = Column(String(66), nullable=True)
    blockchain_block_number = Column(Integer, nullable=True)
    
    # OCR Results
    ocr_text = Column(Text, nullable=True)
    extracted_fields = Column(JSONB, nullable=True)
    
    # Report
    report_url = Column(String(500), nullable=True)
    report_generated_at = Column(DateTime(timezone=True), nullable=True)
    
    # Metadata
    verifier_id = Column(String(100), nullable=True)  # Who requested verification
    institution_hint = Column(String(100), nullable=True)
    
    # Timestamps
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    completed_at = Column(DateTime(timezone=True), nullable=True)
    
    # Relationships
    certificate = relationship("Certificate", back_populates="verifications")
    certificate_id = Column(UUID(as_uuid=True), ForeignKey("certificates.id"), nullable=True)
    
    def __repr__(self):
        return f"<Verification(id={self.verification_id}, status={self.status}, score={self.authenticity_score})>"
