"""
Verification API routes for VidyaPramanik
"""

from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, Form, BackgroundTasks
from sqlalchemy.ext.asyncio import AsyncSession
from typing import Optional
import uuid
import structlog

from core.database import get_db
from core.exceptions import VerificationError, FileProcessingError
from services.verification_service import VerificationService
from services.file_service import FileService
from services.ml_service import MLService
from services.blockchain_service import BlockchainService
from schemas.verification import VerificationResponse, VerificationStatus

logger = structlog.get_logger()
router = APIRouter()


@router.post("/verify", response_model=VerificationResponse)
async def verify_certificate(
    background_tasks: BackgroundTasks,
    file: UploadFile = File(...),
    verifier_id: Optional[str] = Form(None),
    institution_hint: Optional[str] = Form(None),
    db: AsyncSession = Depends(get_db)
):
    """
    Upload and verify a certificate
    
    This endpoint accepts a certificate file (PDF or image) and initiates
    the verification process. Returns a verification ID for tracking.
    """
    try:
        logger.info("Certificate verification started", filename=file.filename)
        
        # Generate verification ID
        verification_id = str(uuid.uuid4())
        
        # Initialize services
        file_service = FileService()
        verification_service = VerificationService(db)
        ml_service = MLService()
        blockchain_service = BlockchainService()
        
        # Process uploaded file
        file_info = await file_service.process_upload(file)
        
        # Create verification record
        verification = await verification_service.create_verification(
            verification_id=verification_id,
            file_info=file_info,
            verifier_id=verifier_id,
            institution_hint=institution_hint
        )
        
        # Start background verification process
        background_tasks.add_task(
            _process_verification,
            verification_id,
            file_info,
            institution_hint
        )
        
        return VerificationResponse(
            verification_id=verification_id,
            cert_hash=file_info["hash"],
            status="processing",
            message="Verification started successfully"
        )
        
    except FileProcessingError as e:
        logger.error("File processing error", error=str(e))
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        logger.error("Verification error", error=str(e), exc_info=True)
        raise HTTPException(status_code=500, detail="Internal server error")


@router.get("/status/{verification_id}", response_model=VerificationStatus)
async def get_verification_status(
    verification_id: str,
    db: AsyncSession = Depends(get_db)
):
    """
    Get verification status and results
    
    Returns the current status and results of a verification process.
    """
    try:
        verification_service = VerificationService(db)
        verification = await verification_service.get_verification(verification_id)
        
        if not verification:
            raise HTTPException(status_code=404, detail="Verification not found")
        
        return VerificationStatus.from_orm(verification)
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error("Status retrieval error", verification_id=verification_id, error=str(e))
        raise HTTPException(status_code=500, detail="Internal server error")


async def _process_verification(
    verification_id: str,
    file_info: dict,
    institution_hint: Optional[str]
):
    """
    Background task to process verification
    
    This function runs the complete verification pipeline including:
    - OCR text extraction
    - ML model analysis
    - Blockchain verification
    - Report generation
    """
    try:
        logger.info("Starting background verification", verification_id=verification_id)
        
        # Initialize services
        verification_service = VerificationService()
        ml_service = MLService()
        blockchain_service = BlockchainService()
        report_service = ReportService()
        
        # Update status to processing
        await verification_service.update_status(verification_id, "processing")
        
        # Step 1: OCR and text extraction
        ocr_results = await ml_service.extract_text(file_info["path"])
        await verification_service.update_ocr_results(verification_id, ocr_results)
        
        # Step 2: ML verification
        ml_results = await ml_service.verify_certificate(
            file_info["path"],
            ocr_results,
            institution_hint
        )
        await verification_service.update_ml_results(verification_id, ml_results)
        
        # Step 3: Blockchain verification
        blockchain_results = await blockchain_service.verify_hash(file_info["hash"])
        await verification_service.update_blockchain_results(verification_id, blockchain_results)
        
        # Step 4: Calculate authenticity score
        authenticity_score = await verification_service.calculate_authenticity_score(
            verification_id,
            ml_results,
            blockchain_results
        )
        
        # Step 5: Generate report
        report_url = await report_service.generate_report(
            verification_id,
            file_info,
            ml_results,
            blockchain_results,
            authenticity_score
        )
        
        # Step 6: Complete verification
        await verification_service.complete_verification(
            verification_id,
            authenticity_score,
            report_url
        )
        
        logger.info("Verification completed", verification_id=verification_id, score=authenticity_score)
        
    except Exception as e:
        logger.error("Background verification failed", verification_id=verification_id, error=str(e))
        await verification_service.update_status(verification_id, "failed")
