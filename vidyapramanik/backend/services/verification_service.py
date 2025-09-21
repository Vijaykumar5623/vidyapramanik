"""
Verification service for VidyaPramanik
Handles the core verification logic and Proof-of-Authenticity Score calculation
"""

import uuid
from typing import Dict, Any, Optional
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
import structlog

from models.verification import Verification
from models.certificate import Certificate
from models.blockchain_anchor import BlockchainAnchor
from core.exceptions import VerificationError, NotFoundError

logger = structlog.get_logger()


class VerificationService:
    """Service for handling certificate verification"""
    
    def __init__(self, db: AsyncSession):
        self.db = db
    
    async def create_verification(
        self,
        verification_id: str,
        file_info: Dict[str, Any],
        verifier_id: Optional[str] = None,
        institution_hint: Optional[str] = None
    ) -> Verification:
        """Create a new verification record"""
        try:
            verification = Verification(
                verification_id=verification_id,
                original_filename=file_info["filename"],
                file_hash=file_info["hash"],
                file_size=file_info["size"],
                file_type=file_info["content_type"],
                verifier_id=verifier_id,
                institution_hint=institution_hint,
                status="processing"
            )
            
            self.db.add(verification)
            await self.db.commit()
            await self.db.refresh(verification)
            
            logger.info("Verification created", verification_id=verification_id)
            return verification
            
        except Exception as e:
            await self.db.rollback()
            logger.error("Failed to create verification", error=str(e))
            raise VerificationError(f"Failed to create verification: {str(e)}")
    
    async def get_verification(self, verification_id: str) -> Optional[Verification]:
        """Get verification by ID"""
        try:
            result = await self.db.execute(
                select(Verification).where(Verification.verification_id == verification_id)
            )
            return result.scalar_one_or_none()
        except Exception as e:
            logger.error("Failed to get verification", verification_id=verification_id, error=str(e))
            raise VerificationError(f"Failed to get verification: {str(e)}")
    
    async def update_status(self, verification_id: str, status: str):
        """Update verification status"""
        try:
            verification = await self.get_verification(verification_id)
            if not verification:
                raise NotFoundError("Verification not found")
            
            verification.status = status
            await self.db.commit()
            
            logger.info("Status updated", verification_id=verification_id, status=status)
        except Exception as e:
            await self.db.rollback()
            logger.error("Failed to update status", error=str(e))
            raise VerificationError(f"Failed to update status: {str(e)}")
    
    async def update_ocr_results(self, verification_id: str, ocr_results: Dict[str, Any]):
        """Update OCR results"""
        try:
            verification = await self.get_verification(verification_id)
            if not verification:
                raise NotFoundError("Verification not found")
            
            verification.ocr_text = ocr_results.get("text", "")
            verification.extracted_fields = ocr_results.get("fields", {})
            await self.db.commit()
            
            logger.info("OCR results updated", verification_id=verification_id)
        except Exception as e:
            await self.db.rollback()
            logger.error("Failed to update OCR results", error=str(e))
            raise VerificationError(f"Failed to update OCR results: {str(e)}")
    
    async def update_ml_results(self, verification_id: str, ml_results: Dict[str, Any]):
        """Update ML verification results"""
        try:
            verification = await self.get_verification(verification_id)
            if not verification:
                raise NotFoundError("Verification not found")
            
            verification.ml_results = ml_results
            verification.layout_score = ml_results.get("layout_score", 0)
            verification.photo_score = ml_results.get("photo_score", 0)
            verification.seal_score = ml_results.get("seal_score", 0)
            verification.signature_score = ml_results.get("signature_score", 0)
            
            await self.db.commit()
            
            logger.info("ML results updated", verification_id=verification_id)
        except Exception as e:
            await self.db.rollback()
            logger.error("Failed to update ML results", error=str(e))
            raise VerificationError(f"Failed to update ML results: {str(e)}")
    
    async def update_blockchain_results(self, verification_id: str, blockchain_results: Dict[str, Any]):
        """Update blockchain verification results"""
        try:
            verification = await self.get_verification(verification_id)
            if not verification:
                raise NotFoundError("Verification not found")
            
            verification.blockchain_verified = blockchain_results.get("is_anchored", False)
            verification.blockchain_tx_hash = blockchain_results.get("tx_hash")
            verification.blockchain_block_number = blockchain_results.get("block_number")
            
            await self.db.commit()
            
            logger.info("Blockchain results updated", verification_id=verification_id)
        except Exception as e:
            await self.db.rollback()
            logger.error("Failed to update blockchain results", error=str(e))
            raise VerificationError(f"Failed to update blockchain results: {str(e)}")
    
    async def calculate_authenticity_score(
        self,
        verification_id: str,
        ml_results: Dict[str, Any],
        blockchain_results: Dict[str, Any]
    ) -> float:
        """
        Calculate Proof-of-Authenticity Score
        
        Formula:
        - Blockchain Verification (50% weight): 0-50 points
        - ML Anomaly Detection (30% weight): 0-30 points  
        - Historical Verification Trends (20% weight): 0-20 points
        
        Total: 0-100 points
        """
        try:
            verification = await self.get_verification(verification_id)
            if not verification:
                raise NotFoundError("Verification not found")
            
            # 1. Blockchain Score (50% weight)
            blockchain_score = 0
            if blockchain_results.get("is_anchored", False):
                blockchain_score = 50  # Full points for anchored certificates
            elif blockchain_results.get("tx_hash"):  # Pending transaction
                blockchain_score = 25  # Half points for pending
            
            # 2. ML Score (30% weight)
            ml_score = 0
            layout_score = ml_results.get("layout_score", 0)
            photo_score = ml_results.get("photo_score", 0)
            seal_score = ml_results.get("seal_score", 0)
            signature_score = ml_results.get("signature_score", 0)
            
            # Calculate average ML confidence (invert anomaly scores)
            avg_ml_confidence = (
                (1 - layout_score) + 
                (1 - photo_score) + 
                (1 - seal_score) + 
                (1 - signature_score)
            ) / 4
            
            ml_score = avg_ml_confidence * 30  # Scale to 30 points
            
            # 3. Historical Score (20% weight)
            historical_score = await self._calculate_historical_score(verification)
            
            # Calculate total score
            total_score = blockchain_score + ml_score + historical_score
            
            # Update verification record
            verification.authenticity_score = total_score
            await self.db.commit()
            
            logger.info(
                "Authenticity score calculated",
                verification_id=verification_id,
                total_score=total_score,
                blockchain_score=blockchain_score,
                ml_score=ml_score,
                historical_score=historical_score
            )
            
            return total_score
            
        except Exception as e:
            logger.error("Failed to calculate authenticity score", error=str(e))
            raise VerificationError(f"Failed to calculate authenticity score: {str(e)}")
    
    async def _calculate_historical_score(self, verification: Verification) -> float:
        """Calculate historical verification trends score"""
        try:
            # Check if certificate exists in registry
            result = await self.db.execute(
                select(Certificate).where(Certificate.cert_hash == verification.file_hash)
            )
            certificate = result.scalar_one_or_none()
            
            if certificate:
                # Certificate found in registry - check institution reputation
                institution = certificate.institution
                
                # Calculate institution trust score based on:
                # - Total certificates issued
                # - Verification success rate
                # - Blockchain anchoring rate
                
                total_certs = institution.total_certificates or 0
                verified_certs = institution.verified_certificates or 0
                
                if total_certs > 0:
                    success_rate = verified_certs / total_certs
                    # Scale success rate to 20 points
                    return success_rate * 20
                else:
                    return 10  # Neutral score for new institutions
            else:
                # Certificate not in registry - check for similar patterns
                # This could be enhanced with more sophisticated pattern analysis
                return 5  # Lower score for unknown certificates
                
        except Exception as e:
            logger.error("Failed to calculate historical score", error=str(e))
            return 10  # Default neutral score
    
    async def complete_verification(
        self,
        verification_id: str,
        authenticity_score: float,
        report_url: str
    ):
        """Complete the verification process"""
        try:
            verification = await self.get_verification(verification_id)
            if not verification:
                raise NotFoundError("Verification not found")
            
            verification.status = "completed"
            verification.authenticity_score = authenticity_score
            verification.report_url = report_url
            verification.completed_at = func.now()
            
            await self.db.commit()
            
            logger.info("Verification completed", verification_id=verification_id, score=authenticity_score)
        except Exception as e:
            await self.db.rollback()
            logger.error("Failed to complete verification", error=str(e))
            raise VerificationError(f"Failed to complete verification: {str(e)}")
    
    def get_risk_assessment(self, score: float) -> Dict[str, Any]:
        """Get risk assessment based on authenticity score"""
        if score >= 90:
            return {
                "risk_level": "low",
                "recommendation": "High confidence genuine certificate",
                "action": "Accept without additional verification"
            }
        elif score >= 50:
            return {
                "risk_level": "medium", 
                "recommendation": "Suspicious - needs manual review",
                "action": "Request additional documentation or contact issuing institution"
            }
        else:
            return {
                "risk_level": "high",
                "recommendation": "Likely fake certificate",
                "action": "Reject and report to authorities if necessary"
            }
