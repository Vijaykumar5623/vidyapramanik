"""
Blockchain anchor model for VidyaPramanik
"""

from sqlalchemy import Column, String, DateTime, Integer, ForeignKey
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
import uuid
from core.database import Base


class BlockchainAnchor(Base):
    """Blockchain anchor record model"""
    
    __tablename__ = "blockchain_anchors"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    
    # Certificate reference
    certificate_id = Column(UUID(as_uuid=True), ForeignKey("certificates.id"), nullable=False)
    cert_hash = Column(String(64), nullable=False, index=True)
    
    # Blockchain transaction details
    tx_hash = Column(String(66), nullable=False, unique=True, index=True)
    block_number = Column(Integer, nullable=False)
    gas_used = Column(Integer, nullable=True)
    gas_price = Column(String(20), nullable=True)
    
    # Transaction metadata
    anchorer_address = Column(String(42), nullable=False)  # Ethereum address
    institution_id = Column(UUID(as_uuid=True), ForeignKey("institutions.id"), nullable=True)
    
    # Status
    status = Column(String(20), default="pending")  # pending, confirmed, failed
    confirmation_count = Column(Integer, default=0)
    
    # Timestamps
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    confirmed_at = Column(DateTime(timezone=True), nullable=True)
    
    # Relationships
    certificate = relationship("Certificate", back_populates="blockchain_anchors")
    institution = relationship("Institution")
    
    def __repr__(self):
        return f"<BlockchainAnchor(tx_hash={self.tx_hash}, cert_hash={self.cert_hash[:16]}...)>"
