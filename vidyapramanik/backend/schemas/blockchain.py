"""
Blockchain schemas for VidyaPramanik
"""

from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime


class AnchorRequest(BaseModel):
    """Request model for anchoring certificate"""
    cert_hash: str = Field(..., description="SHA-256 hash of the certificate")
    institution_token: str = Field(..., description="Institution authentication token")
    reason: Optional[str] = Field(None, description="Reason for anchoring")


class AnchorResponse(BaseModel):
    """Response model for anchoring certificate"""
    tx_hash: str = Field(..., description="Blockchain transaction hash")
    block_number: int = Field(..., description="Block number")
    gas_used: Optional[int] = Field(None, description="Gas used for transaction")
    status: str = Field(..., description="Transaction status")
    explorer_url: str = Field(..., description="Etherscan URL for transaction")


class LookupResponse(BaseModel):
    """Response model for blockchain lookup"""
    cert_hash: str = Field(..., description="Certificate hash")
    is_anchored: bool = Field(..., description="Whether certificate is anchored")
    anchorer_address: Optional[str] = Field(None, description="Address that anchored the certificate")
    block_number: Optional[int] = Field(None, description="Block number")
    timestamp: Optional[datetime] = Field(None, description="Anchoring timestamp")
    tx_hash: Optional[str] = Field(None, description="Transaction hash")
    explorer_url: Optional[str] = Field(None, description="Etherscan URL")


class TransactionStatus(BaseModel):
    """Blockchain transaction status"""
    tx_hash: str = Field(..., description="Transaction hash")
    status: str = Field(..., description="Transaction status")
    confirmations: int = Field(..., description="Number of confirmations")
    block_number: Optional[int] = Field(None, description="Block number")
    gas_used: Optional[int] = Field(None, description="Gas used")
    explorer_url: str = Field(..., description="Etherscan URL")
