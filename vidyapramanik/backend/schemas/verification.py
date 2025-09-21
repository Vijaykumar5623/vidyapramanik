"""
Verification schemas for VidyaPramanik
"""

from pydantic import BaseModel, Field
from typing import Optional, Dict, Any, List
from datetime import datetime
from enum import Enum


class VerificationStatus(str, Enum):
    PROCESSING = "processing"
    COMPLETED = "completed"
    FAILED = "failed"


class VerificationResponse(BaseModel):
    """Response model for verification initiation"""
    verification_id: str
    cert_hash: str
    status: str
    message: str


class VerificationStatus(BaseModel):
    """Response model for verification status"""
    verification_id: str
    status: VerificationStatus
    authenticity_score: Optional[float] = None
    
    # ML Results
    layout_score: Optional[float] = None
    photo_score: Optional[float] = None
    seal_score: Optional[float] = None
    signature_score: Optional[float] = None
    
    # Blockchain Results
    blockchain_verified: bool = False
    blockchain_tx_hash: Optional[str] = None
    blockchain_block_number: Optional[int] = None
    
    # OCR Results
    extracted_fields: Optional[Dict[str, Any]] = None
    
    # Report
    report_url: Optional[str] = None
    
    # Timestamps
    created_at: datetime
    completed_at: Optional[datetime] = None
    
    class Config:
        from_attributes = True


class MLResult(BaseModel):
    """ML verification result"""
    score: float = Field(..., ge=0, le=1)
    confidence: float = Field(..., ge=0, le=1)
    anomalies: List[Dict[str, Any]] = []
    explanation: str = ""


class BlockchainResult(BaseModel):
    """Blockchain verification result"""
    is_anchored: bool = False
    tx_hash: Optional[str] = None
    block_number: Optional[int] = None
    anchorer_address: Optional[str] = None
    timestamp: Optional[datetime] = None
    confirmations: int = 0


class AuthenticityScore(BaseModel):
    """Proof-of-Authenticity Score breakdown"""
    total_score: float = Field(..., ge=0, le=100)
    blockchain_score: float = Field(..., ge=0, le=50)
    ml_score: float = Field(..., ge=0, le=30)
    historical_score: float = Field(..., ge=0, le=20)
    
    # Risk assessment
    risk_level: str = Field(..., description="low, medium, high")
    recommendation: str = Field(..., description="Recommended action")
    
    # Breakdown
    breakdown: Dict[str, Any] = {}
