"""
ML service for VidyaPramanik
Orchestrates ML microservices and provides unified interface
"""

import httpx
import asyncio
from typing import Dict, Any, List, Optional
import structlog

from core.config import settings
from core.exceptions import MLServiceError

logger = structlog.get_logger()


class MLService:
    """Service for orchestrating ML microservices"""
    
    def __init__(self):
        self.layout_service_url = settings.ML_LAYOUT_SERVICE_URL
        self.photo_service_url = settings.ML_PHOTO_SERVICE_URL
        self.seal_service_url = settings.ML_SEAL_SERVICE_URL
        self.signature_service_url = settings.ML_SIGNATURE_SERVICE_URL
        
        self.timeout = httpx.Timeout(30.0)
    
    async def extract_text(self, file_path: str) -> Dict[str, Any]:
        """
        Extract text from certificate using OCR
        
        Args:
            file_path: Path to the certificate file
            
        Returns:
            Dict containing extracted text and structured fields
        """
        try:
            logger.info("Starting OCR text extraction", file_path=file_path)
            
            # For now, we'll simulate OCR extraction
            # In a real implementation, this would use pytesseract or similar
            extracted_text = await self._simulate_ocr_extraction(file_path)
            
            # Parse structured fields from text
            fields = await self._parse_certificate_fields(extracted_text)
            
            result = {
                "text": extracted_text,
                "fields": fields,
                "confidence": 0.95,
                "language": "en"
            }
            
            logger.info("OCR extraction completed", fields_found=len(fields))
            return result
            
        except Exception as e:
            logger.error("OCR extraction failed", error=str(e))
            raise MLServiceError(f"OCR extraction failed: {str(e)}")
    
    async def verify_certificate(
        self,
        file_path: str,
        ocr_results: Dict[str, Any],
        institution_hint: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Run complete ML verification pipeline
        
        Args:
            file_path: Path to certificate file
            ocr_results: OCR extraction results
            institution_hint: Optional institution hint
            
        Returns:
            Combined ML verification results
        """
        try:
            logger.info("Starting ML verification pipeline", file_path=file_path)
            
            # Run all ML services in parallel
            tasks = [
                self._verify_layout(file_path),
                self._verify_photo(file_path),
                self._verify_seal(file_path),
                self._verify_signature(file_path)
            ]
            
            results = await asyncio.gather(*tasks, return_exceptions=True)
            
            # Process results
            layout_result = results[0] if not isinstance(results[0], Exception) else {}
            photo_result = results[1] if not isinstance(results[1], Exception) else {}
            seal_result = results[2] if not isinstance(results[2], Exception) else {}
            signature_result = results[3] if not isinstance(results[3], Exception) else {}
            
            # Combine results
            combined_result = {
                "layout_score": layout_result.get("layout_anomaly_score", 0),
                "photo_score": photo_result.get("photo_tamper_score", 0),
                "seal_score": seal_result.get("seal_tamper_score", 0),
                "signature_score": signature_result.get("signature_tamper_score", 0),
                "overall_confidence": self._calculate_overall_confidence([
                    layout_result, photo_result, seal_result, signature_result
                ]),
                "anomalies": self._extract_anomalies([
                    layout_result, photo_result, seal_result, signature_result
                ]),
                "saliency_maps": {
                    "layout": layout_result.get("saliency_map_path"),
                    "photo": photo_result.get("saliency_map_path"),
                    "seal": seal_result.get("saliency_map_path"),
                    "signature": signature_result.get("saliency_map_path")
                },
                "detailed_results": {
                    "layout": layout_result,
                    "photo": photo_result,
                    "seal": seal_result,
                    "signature": signature_result
                }
            }
            
            logger.info("ML verification completed", 
                       overall_confidence=combined_result["overall_confidence"])
            
            return combined_result
            
        except Exception as e:
            logger.error("ML verification failed", error=str(e))
            raise MLServiceError(f"ML verification failed: {str(e)}")
    
    async def _verify_layout(self, file_path: str) -> Dict[str, Any]:
        """Verify certificate layout"""
        try:
            async with httpx.AsyncClient(timeout=self.timeout) as client:
                with open(file_path, "rb") as f:
                    files = {"file": f}
                    response = await client.post(
                        f"{self.layout_service_url}/predict",
                        files=files
                    )
                    response.raise_for_status()
                    return response.json()
        except Exception as e:
            logger.error("Layout verification failed", error=str(e))
            return {"layout_anomaly_score": 0.5, "confidence": 0.5}
    
    async def _verify_photo(self, file_path: str) -> Dict[str, Any]:
        """Verify certificate photo"""
        try:
            async with httpx.AsyncClient(timeout=self.timeout) as client:
                with open(file_path, "rb") as f:
                    files = {"file": f}
                    response = await client.post(
                        f"{self.photo_service_url}/predict",
                        files=files
                    )
                    response.raise_for_status()
                    return response.json()
        except Exception as e:
            logger.error("Photo verification failed", error=str(e))
            return {"photo_tamper_score": 0.5, "confidence": 0.5}
    
    async def _verify_seal(self, file_path: str) -> Dict[str, Any]:
        """Verify certificate seal"""
        try:
            async with httpx.AsyncClient(timeout=self.timeout) as client:
                with open(file_path, "rb") as f:
                    files = {"file": f}
                    response = await client.post(
                        f"{self.seal_service_url}/predict",
                        files=files
                    )
                    response.raise_for_status()
                    return response.json()
        except Exception as e:
            logger.error("Seal verification failed", error=str(e))
            return {"seal_tamper_score": 0.5, "confidence": 0.5}
    
    async def _verify_signature(self, file_path: str) -> Dict[str, Any]:
        """Verify certificate signature"""
        try:
            async with httpx.AsyncClient(timeout=self.timeout) as client:
                with open(file_path, "rb") as f:
                    files = {"file": f}
                    response = await client.post(
                        f"{self.signature_service_url}/predict",
                        files=files
                    )
                    response.raise_for_status()
                    return response.json()
        except Exception as e:
            logger.error("Signature verification failed", error=str(e))
            return {"signature_tamper_score": 0.5, "confidence": 0.5}
    
    async def _simulate_ocr_extraction(self, file_path: str) -> str:
        """Simulate OCR text extraction"""
        # In a real implementation, this would use pytesseract
        # For now, return sample certificate text
        return """
        UNIVERSITY OF TECHNOLOGY
        CERTIFICATE OF COMPLETION
        
        This is to certify that
        JOHN DOE
        Roll Number: 2023001
        has successfully completed the course
        Bachelor of Technology in Computer Science
        with Grade: A+
        Marks Obtained: 95%
        
        Date of Issue: 15th June 2023
        Certificate ID: CERT-2023-001
        
        Registrar Signature: [Signature]
        University Seal: [Seal]
        """
    
    async def _parse_certificate_fields(self, text: str) -> Dict[str, Any]:
        """Parse structured fields from certificate text"""
        import re
        
        fields = {}
        
        # Extract student name
        name_match = re.search(r'This is to certify that\s+([A-Z\s]+)', text)
        if name_match:
            fields["student_name"] = name_match.group(1).strip()
        
        # Extract roll number
        roll_match = re.search(r'Roll Number:\s*(\d+)', text)
        if roll_match:
            fields["roll_number"] = roll_match.group(1)
        
        # Extract course
        course_match = re.search(r'course\s+([^with]+)', text)
        if course_match:
            fields["course"] = course_match.group(1).strip()
        
        # Extract grade
        grade_match = re.search(r'Grade:\s*([A-F][+-]?)', text)
        if grade_match:
            fields["grade"] = grade_match.group(1)
        
        # Extract marks
        marks_match = re.search(r'Marks Obtained:\s*(\d+%)', text)
        if marks_match:
            fields["marks"] = marks_match.group(1)
        
        # Extract certificate ID
        cert_id_match = re.search(r'Certificate ID:\s*([A-Z0-9-]+)', text)
        if cert_id_match:
            fields["certificate_id"] = cert_id_match.group(1)
        
        # Extract issue date
        date_match = re.search(r'Date of Issue:\s*([^Certificate]+)', text)
        if date_match:
            fields["issue_date"] = date_match.group(1).strip()
        
        return fields
    
    def _calculate_overall_confidence(self, results: List[Dict[str, Any]]) -> float:
        """Calculate overall confidence from individual results"""
        confidences = []
        for result in results:
            if isinstance(result, dict) and "confidence" in result:
                confidences.append(result["confidence"])
        
        if not confidences:
            return 0.5  # Default confidence
        
        return sum(confidences) / len(confidences)
    
    def _extract_anomalies(self, results: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Extract anomalies from ML results"""
        anomalies = []
        
        for i, result in enumerate(results):
            if isinstance(result, dict):
                anomaly_score = result.get("layout_anomaly_score", 
                                         result.get("photo_tamper_score",
                                         result.get("seal_tamper_score",
                                         result.get("signature_tamper_score", 0))))
                
                if anomaly_score > 0.3:  # Threshold for anomaly
                    anomalies.append({
                        "type": ["layout", "photo", "seal", "signature"][i],
                        "score": anomaly_score,
                        "explanation": result.get("explanation", "Anomaly detected"),
                        "confidence": result.get("confidence", 0.5)
                    })
        
        return anomalies
