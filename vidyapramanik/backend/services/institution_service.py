"""
Institution service for VidyaPramanik
Handles institution management and bulk operations
"""

import csv
import io
from typing import Dict, Any, List, Optional
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func
import structlog

from core.exceptions import FileProcessingError, VerificationError
from models.institution import Institution
from models.certificate import Certificate

logger = structlog.get_logger()


class InstitutionService:
    """Service for institution operations"""
    
    def __init__(self, db: AsyncSession):
        self.db = db
    
    async def process_bulk_upload(
        self,
        file,
        institution_id: str
    ) -> Dict[str, Any]:
        """
        Process bulk certificate upload from CSV
        
        Args:
            file: Uploaded CSV file
            institution_id: Institution ID
            
        Returns:
            Upload processing results
        """
        try:
            logger.info("Processing bulk upload", institution_id=institution_id)
            
            # Read CSV content
            content = await file.read()
            csv_content = content.decode('utf-8')
            
            # Parse CSV
            csv_reader = csv.DictReader(io.StringIO(csv_content))
            
            total_records = 0
            successful = 0
            failed = 0
            errors = []
            
            # Get institution
            institution = await self._get_institution(institution_id)
            
            for row_num, row in enumerate(csv_reader, start=2):  # Start at 2 (header is row 1)
                total_records += 1
                
                try:
                    # Validate required fields
                    required_fields = ['cert_id', 'cert_hash', 'student_name', 'course', 'issue_date']
                    missing_fields = [field for field in required_fields if not row.get(field)]
                    
                    if missing_fields:
                        errors.append(f"Row {row_num}: Missing required fields: {', '.join(missing_fields)}")
                        failed += 1
                        continue
                    
                    # Create certificate record
                    certificate = Certificate(
                        cert_id=row['cert_id'],
                        cert_hash=row['cert_hash'],
                        student_name=row['student_name'],
                        roll_number=row.get('roll_number'),
                        course=row['course'],
                        institution_id=institution_id,
                        institution_name=institution.name,
                        issue_date=row['issue_date'],
                        grade=row.get('grade'),
                        marks=row.get('marks'),
                        metadata=row  # Store all CSV data as metadata
                    )
                    
                    self.db.add(certificate)
                    successful += 1
                    
                except Exception as e:
                    errors.append(f"Row {row_num}: {str(e)}")
                    failed += 1
            
            # Update institution statistics
            institution.total_certificates += successful
            await self.db.commit()
            
            result = {
                "total": total_records,
                "successful": successful,
                "failed": failed,
                "errors": errors
            }
            
            logger.info("Bulk upload completed", **result)
            return result
            
        except Exception as e:
            await self.db.rollback()
            logger.error("Bulk upload failed", error=str(e))
            raise FileProcessingError(f"Bulk upload failed: {str(e)}")
    
    async def get_dashboard_data(self, institution_id: str) -> Dict[str, Any]:
        """
        Get institution dashboard data
        
        Args:
            institution_id: Institution ID
            
        Returns:
            Dashboard data
        """
        try:
            institution = await self._get_institution(institution_id)
            
            # Get certificate statistics
            cert_stats = await self._get_certificate_stats(institution_id)
            
            # Get recent certificates
            recent_certificates = await self._get_recent_certificates(institution_id, limit=10)
            
            # Get verification trends
            verification_trends = await self._get_verification_trends(institution_id)
            
            # Get blockchain statistics
            blockchain_stats = await self._get_blockchain_stats(institution_id)
            
            return {
                "institution": {
                    "id": str(institution.id),
                    "name": institution.name,
                    "code": institution.institution_code,
                    "email": institution.email,
                    "is_verified": institution.is_verified,
                    "total_certificates": institution.total_certificates,
                    "verified_certificates": institution.verified_certificates
                },
                "statistics": cert_stats,
                "recent_certificates": recent_certificates,
                "verification_trends": verification_trends,
                "blockchain_stats": blockchain_stats
            }
            
        except Exception as e:
            logger.error("Dashboard data retrieval failed", error=str(e))
            raise VerificationError(f"Dashboard data retrieval failed: {str(e)}")
    
    async def get_certificates(
        self,
        institution_id: str,
        page: int = 1,
        limit: int = 50
    ) -> Dict[str, Any]:
        """
        Get institution's certificates with pagination
        
        Args:
            institution_id: Institution ID
            page: Page number
            limit: Records per page
            
        Returns:
            Paginated certificates
        """
        try:
            offset = (page - 1) * limit
            
            # Get certificates
            result = await self.db.execute(
                select(Certificate)
                .where(Certificate.institution_id == institution_id)
                .order_by(Certificate.created_at.desc())
                .offset(offset)
                .limit(limit)
            )
            certificates = result.scalars().all()
            
            # Get total count
            count_result = await self.db.execute(
                select(func.count(Certificate.id))
                .where(Certificate.institution_id == institution_id)
            )
            total_count = count_result.scalar()
            
            # Convert to dict
            cert_data = []
            for cert in certificates:
                cert_data.append({
                    "id": str(cert.id),
                    "cert_id": cert.cert_id,
                    "student_name": cert.student_name,
                    "course": cert.course,
                    "issue_date": cert.issue_date.isoformat() if cert.issue_date else None,
                    "is_anchored": cert.is_anchored,
                    "created_at": cert.created_at.isoformat()
                })
            
            return {
                "certificates": cert_data,
                "pagination": {
                    "page": page,
                    "limit": limit,
                    "total": total_count,
                    "pages": (total_count + limit - 1) // limit
                }
            }
            
        except Exception as e:
            logger.error("Certificates retrieval failed", error=str(e))
            raise VerificationError(f"Certificates retrieval failed: {str(e)}")
    
    async def register_institution(self, institution_data: Dict[str, Any]) -> Institution:
        """
        Register a new institution
        
        Args:
            institution_data: Institution data
            
        Returns:
            Institution object
        """
        try:
            institution = Institution(
                institution_code=institution_data["institution_code"],
                name=institution_data["name"],
                email=institution_data.get("email"),
                phone=institution_data.get("phone"),
                address=institution_data.get("address"),
                type=institution_data.get("type"),
                accreditation=institution_data.get("accreditation"),
                wallet_address=institution_data.get("wallet_address"),
                is_active=True,
                is_verified=False  # Requires manual verification
            )
            
            self.db.add(institution)
            await self.db.commit()
            await self.db.refresh(institution)
            
            logger.info("Institution registered", institution_id=institution.id)
            return institution
            
        except Exception as e:
            await self.db.rollback()
            logger.error("Institution registration failed", error=str(e))
            raise VerificationError(f"Institution registration failed: {str(e)}")
    
    async def _get_institution(self, institution_id: str) -> Institution:
        """Get institution by ID"""
        result = await self.db.execute(
            select(Institution).where(Institution.id == institution_id)
        )
        institution = result.scalar_one_or_none()
        
        if not institution:
            raise VerificationError("Institution not found")
        
        return institution
    
    async def _get_certificate_stats(self, institution_id: str) -> Dict[str, Any]:
        """Get certificate statistics"""
        # Total certificates
        total_result = await self.db.execute(
            select(func.count(Certificate.id))
            .where(Certificate.institution_id == institution_id)
        )
        total_certificates = total_result.scalar()
        
        # Anchored certificates
        anchored_result = await self.db.execute(
            select(func.count(Certificate.id))
            .where(Certificate.institution_id == institution_id)
            .where(Certificate.is_anchored == True)
        )
        anchored_certificates = anchored_result.scalar()
        
        return {
            "total_certificates": total_certificates,
            "anchored_certificates": anchored_certificates,
            "anchoring_rate": (anchored_certificates / total_certificates * 100) if total_certificates > 0 else 0
        }
    
    async def _get_recent_certificates(self, institution_id: str, limit: int = 10) -> List[Dict[str, Any]]:
        """Get recent certificates"""
        result = await self.db.execute(
            select(Certificate)
            .where(Certificate.institution_id == institution_id)
            .order_by(Certificate.created_at.desc())
            .limit(limit)
        )
        certificates = result.scalars().all()
        
        return [
            {
                "cert_id": cert.cert_id,
                "student_name": cert.student_name,
                "course": cert.course,
                "issue_date": cert.issue_date.isoformat() if cert.issue_date else None,
                "is_anchored": cert.is_anchored,
                "created_at": cert.created_at.isoformat()
            }
            for cert in certificates
        ]
    
    async def _get_verification_trends(self, institution_id: str) -> Dict[str, Any]:
        """Get verification trends (simplified)"""
        # This would typically involve more complex analytics
        return {
            "monthly_verifications": [],
            "success_rate": 95.5,
            "average_score": 87.3
        }
    
    async def _get_blockchain_stats(self, institution_id: str) -> Dict[str, Any]:
        """Get blockchain statistics"""
        # This would involve querying blockchain anchor records
        return {
            "total_anchors": 0,
            "pending_transactions": 0,
            "gas_used_total": 0
        }
