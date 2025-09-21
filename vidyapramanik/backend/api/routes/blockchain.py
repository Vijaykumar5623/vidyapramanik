"""
Blockchain API routes for VidyaPramanik
"""

from fastapi import APIRouter, Depends, HTTPException, Body
from sqlalchemy.ext.asyncio import AsyncSession
from typing import Dict, Any
import structlog

from core.database import get_db
from core.exceptions import BlockchainError, AuthenticationError
from services.blockchain_service import BlockchainService
from services.auth_service import AuthService
from schemas.blockchain import AnchorRequest, AnchorResponse, LookupResponse

logger = structlog.get_logger()
router = APIRouter()


@router.post("/anchor", response_model=AnchorResponse)
async def anchor_certificate(
    request: AnchorRequest,
    db: AsyncSession = Depends(get_db),
    auth: AuthService = Depends(AuthService)
):
    """
    Anchor a certificate hash to the blockchain
    
    This endpoint allows institutions to anchor certificate hashes
    to the Ethereum Sepolia blockchain for tamper-proof verification.
    """
    try:
        # Verify institution authentication
        institution = await auth.verify_institution_token(request.institution_token)
        
        logger.info("Certificate anchoring started", 
                   cert_hash=request.cert_hash, 
                   institution=institution.name)
        
        # Initialize blockchain service
        blockchain_service = BlockchainService(db)
        
        # Anchor the certificate hash
        anchor_result = await blockchain_service.anchor_certificate(
            cert_hash=request.cert_hash,
            institution_id=institution.id,
            reason=request.reason
        )
        
        return AnchorResponse(
            tx_hash=anchor_result["tx_hash"],
            block_number=anchor_result["block_number"],
            gas_used=anchor_result["gas_used"],
            status="pending",
            explorer_url=f"https://sepolia.etherscan.io/tx/{anchor_result['tx_hash']}"
        )
        
    except AuthenticationError as e:
        logger.error("Authentication error", error=str(e))
        raise HTTPException(status_code=401, detail=str(e))
    except BlockchainError as e:
        logger.error("Blockchain error", error=str(e))
        raise HTTPException(status_code=500, detail=str(e))
    except Exception as e:
        logger.error("Anchoring error", error=str(e), exc_info=True)
        raise HTTPException(status_code=500, detail="Internal server error")


@router.get("/lookup/{cert_hash}", response_model=LookupResponse)
async def lookup_certificate(
    cert_hash: str,
    db: AsyncSession = Depends(get_db)
):
    """
    Lookup certificate hash on blockchain
    
    Returns blockchain verification information for a given certificate hash.
    """
    try:
        logger.info("Blockchain lookup started", cert_hash=cert_hash)
        
        blockchain_service = BlockchainService(db)
        
        # Lookup certificate on blockchain
        lookup_result = await blockchain_service.lookup_certificate(cert_hash)
        
        if not lookup_result:
            raise HTTPException(status_code=404, detail="Certificate not found on blockchain")
        
        return LookupResponse(
            cert_hash=cert_hash,
            is_anchored=True,
            anchorer_address=lookup_result["anchorer"],
            block_number=lookup_result["block_number"],
            timestamp=lookup_result["timestamp"],
            tx_hash=lookup_result["tx_hash"],
            explorer_url=f"https://sepolia.etherscan.io/tx/{lookup_result['tx_hash']}"
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error("Lookup error", cert_hash=cert_hash, error=str(e))
        raise HTTPException(status_code=500, detail="Internal server error")


@router.get("/status/{tx_hash}")
async def get_transaction_status(
    tx_hash: str,
    db: AsyncSession = Depends(get_db)
):
    """
    Get blockchain transaction status
    
    Returns the current status and confirmation count of a blockchain transaction.
    """
    try:
        blockchain_service = BlockchainService(db)
        
        tx_status = await blockchain_service.get_transaction_status(tx_hash)
        
        if not tx_status:
            raise HTTPException(status_code=404, detail="Transaction not found")
        
        return {
            "tx_hash": tx_hash,
            "status": tx_status["status"],
            "confirmations": tx_status["confirmations"],
            "block_number": tx_status["block_number"],
            "gas_used": tx_status["gas_used"],
            "explorer_url": f"https://sepolia.etherscan.io/tx/{tx_hash}"
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error("Transaction status error", tx_hash=tx_hash, error=str(e))
        raise HTTPException(status_code=500, detail="Internal server error")
