"""
Institution schemas for VidyaPramanik
"""

from pydantic import BaseModel, Field
from typing import Optional, List, Dict, Any
from datetime import datetime
from uuid import UUID


class InstitutionResponse(BaseModel):
    """Response model for institution"""
    id: UUID
    institution_code: str
    name: str
    email: Optional[str] = None
    phone: Optional[str] = None
    address: Optional[str] = None
    type: Optional[str] = None
    accreditation: Optional[str] = None
    wallet_address: Optional[str] = None
    is_verified: bool = False
    is_active: bool = True
    total_certificates: int = 0
    verified_certificates: int = 0
    created_at: datetime
    
    class Config:
        from_attributes = True


class BulkUploadResponse(BaseModel):
    """Response model for bulk upload"""
    total_records: int = Field(..., description="Total records in CSV")
    successful: int = Field(..., description="Successfully processed records")
    failed: int = Field(..., description="Failed records")
    errors: List[str] = Field(default_factory=list, description="Error messages")


class InstitutionDashboard(BaseModel):
    """Institution dashboard data"""
    institution: InstitutionResponse
    statistics: Dict[str, Any] = Field(default_factory=dict)
    recent_certificates: List[Dict[str, Any]] = Field(default_factory=list)
    verification_trends: Dict[str, Any] = Field(default_factory=dict)
    blockchain_stats: Dict[str, Any] = Field(default_factory=dict)


class InstitutionRegistration(BaseModel):
    """Institution registration request"""
    institution_code: str = Field(..., description="Unique institution code")
    name: str = Field(..., description="Institution name")
    email: str = Field(..., description="Contact email")
    phone: Optional[str] = Field(None, description="Contact phone")
    address: Optional[str] = Field(None, description="Institution address")
    type: Optional[str] = Field(None, description="Institution type")
    accreditation: Optional[str] = Field(None, description="Accreditation body")
    wallet_address: Optional[str] = Field(None, description="Ethereum wallet address")
