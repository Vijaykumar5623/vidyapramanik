"""
Institution API routes for VidyaPramanik
"""

from fastapi import APIRouter, Depends, HTTPException, UploadFile, File
from sqlalchemy.ext.asyncio import AsyncSession
from typing import List
import structlog

from core.database import get_db
from core.exceptions import AuthenticationError, FileProcessingError
from services.institution_service import InstitutionService
from services.auth_service import AuthService
from schemas.institution import InstitutionResponse, BulkUploadResponse

logger = structlog.get_logger()
router = APIRouter()


@router.post("/upload", response_model=BulkUploadResponse)
async def bulk_upload_certificates(
    file: UploadFile = File(...),
    db: AsyncSession = Depends(get_db),
    auth: AuthService = Depends(AuthService)
):
    """
    Bulk upload certificate registry
    
    Allows institutions to upload a CSV file containing certificate records
    for bulk registration in the system.
    """
    try:
        # Verify institution authentication
        institution = await auth.verify_institution_token()
        
        logger.info("Bulk upload started", 
                   filename=file.filename, 
                   institution=institution.name)
        
        # Initialize services
        institution_service = InstitutionService(db)
        
        # Process CSV file
        upload_result = await institution_service.process_bulk_upload(
            file=file,
            institution_id=institution.id
        )
        
        return BulkUploadResponse(
            total_records=upload_result["total"],
            successful=upload_result["successful"],
            failed=upload_result["failed"],
            errors=upload_result["errors"]
        )
        
    except AuthenticationError as e:
        logger.error("Authentication error", error=str(e))
        raise HTTPException(status_code=401, detail=str(e))
    except FileProcessingError as e:
        logger.error("File processing error", error=str(e))
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        logger.error("Bulk upload error", error=str(e), exc_info=True)
        raise HTTPException(status_code=500, detail="Internal server error")


@router.get("/dashboard")
async def get_institution_dashboard(
    db: AsyncSession = Depends(get_db),
    auth: AuthService = Depends(AuthService)
):
    """
    Get institution dashboard data
    
    Returns analytics and statistics for the authenticated institution.
    """
    try:
        # Verify institution authentication
        institution = await auth.verify_institution_token()
        
        institution_service = InstitutionService(db)
        
        # Get dashboard data
        dashboard_data = await institution_service.get_dashboard_data(institution.id)
        
        return dashboard_data
        
    except AuthenticationError as e:
        logger.error("Authentication error", error=str(e))
        raise HTTPException(status_code=401, detail=str(e))
    except Exception as e:
        logger.error("Dashboard error", error=str(e), exc_info=True)
        raise HTTPException(status_code=500, detail="Internal server error")


@router.get("/certificates")
async def get_institution_certificates(
    page: int = 1,
    limit: int = 50,
    db: AsyncSession = Depends(get_db),
    auth: AuthService = Depends(AuthService)
):
    """
    Get institution's certificates
    
    Returns paginated list of certificates issued by the authenticated institution.
    """
    try:
        # Verify institution authentication
        institution = await auth.verify_institution_token()
        
        institution_service = InstitutionService(db)
        
        # Get certificates
        certificates = await institution_service.get_certificates(
            institution_id=institution.id,
            page=page,
            limit=limit
        )
        
        return certificates
        
    except AuthenticationError as e:
        logger.error("Authentication error", error=str(e))
        raise HTTPException(status_code=401, detail=str(e))
    except Exception as e:
        logger.error("Certificates retrieval error", error=str(e), exc_info=True)
        raise HTTPException(status_code=500, detail="Internal server error")


@router.post("/register")
async def register_institution(
    institution_data: dict,
    db: AsyncSession = Depends(get_db)
):
    """
    Register a new institution
    
    Allows new institutions to register with the platform.
    """
    try:
        logger.info("Institution registration started", name=institution_data.get("name"))
        
        institution_service = InstitutionService(db)
        
        # Register institution
        institution = await institution_service.register_institution(institution_data)
        
        return InstitutionResponse.from_orm(institution)
        
    except Exception as e:
        logger.error("Institution registration error", error=str(e), exc_info=True)
        raise HTTPException(status_code=500, detail="Internal server error")
