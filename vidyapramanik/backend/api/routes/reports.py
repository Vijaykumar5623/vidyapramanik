"""
Reports API routes for VidyaPramanik
"""

from fastapi import APIRouter, Depends, HTTPException, Response
from sqlalchemy.ext.asyncio import AsyncSession
from typing import Optional
import structlog

from core.database import get_db
from core.exceptions import NotFoundError
from services.report_service import ReportService
from services.verification_service import VerificationService

logger = structlog.get_logger()
router = APIRouter()


@router.get("/{verification_id}")
async def get_verification_report(
    verification_id: str,
    format: Optional[str] = "html",
    db: AsyncSession = Depends(get_db)
):
    """
    Get verification report
    
    Returns the forensic trust report for a verification in HTML or PDF format.
    """
    try:
        logger.info("Report generation started", verification_id=verification_id, format=format)
        
        # Initialize services
        verification_service = VerificationService(db)
        report_service = ReportService()
        
        # Get verification data
        verification = await verification_service.get_verification(verification_id)
        
        if not verification:
            raise HTTPException(status_code=404, detail="Verification not found")
        
        if verification.status != "completed":
            raise HTTPException(status_code=400, detail="Verification not completed yet")
        
        # Generate report
        if format.lower() == "pdf":
            report_content = await report_service.generate_pdf_report(verification)
            return Response(
                content=report_content,
                media_type="application/pdf",
                headers={"Content-Disposition": f"attachment; filename=report_{verification_id}.pdf"}
            )
        else:
            report_content = await report_service.generate_html_report(verification)
            return Response(
                content=report_content,
                media_type="text/html"
            )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error("Report generation error", verification_id=verification_id, error=str(e))
        raise HTTPException(status_code=500, detail="Internal server error")


@router.get("/{verification_id}/download")
async def download_report(
    verification_id: str,
    format: str = "pdf",
    db: AsyncSession = Depends(get_db)
):
    """
    Download verification report
    
    Downloads the forensic trust report as a file.
    """
    try:
        logger.info("Report download started", verification_id=verification_id, format=format)
        
        # Initialize services
        verification_service = VerificationService(db)
        report_service = ReportService()
        
        # Get verification data
        verification = await verification_service.get_verification(verification_id)
        
        if not verification:
            raise HTTPException(status_code=404, detail="Verification not found")
        
        if verification.status != "completed":
            raise HTTPException(status_code=400, detail="Verification not completed yet")
        
        # Generate and return report
        if format.lower() == "pdf":
            report_content = await report_service.generate_pdf_report(verification)
            return Response(
                content=report_content,
                media_type="application/pdf",
                headers={"Content-Disposition": f"attachment; filename=vidyapramanik_report_{verification_id}.pdf"}
            )
        else:
            report_content = await report_service.generate_html_report(verification)
            return Response(
                content=report_content,
                media_type="text/html",
                headers={"Content-Disposition": f"attachment; filename=vidyapramanik_report_{verification_id}.html"}
            )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error("Report download error", verification_id=verification_id, error=str(e))
        raise HTTPException(status_code=500, detail="Internal server error")


@router.get("/{verification_id}/summary")
async def get_report_summary(
    verification_id: str,
    db: AsyncSession = Depends(get_db)
):
    """
    Get report summary
    
    Returns a JSON summary of the verification report.
    """
    try:
        verification_service = VerificationService(db)
        report_service = ReportService()
        
        # Get verification data
        verification = await verification_service.get_verification(verification_id)
        
        if not verification:
            raise HTTPException(status_code=404, detail="Verification not found")
        
        # Generate summary
        summary = await report_service.generate_summary(verification)
        
        return summary
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error("Report summary error", verification_id=verification_id, error=str(e))
        raise HTTPException(status_code=500, detail="Internal server error")
