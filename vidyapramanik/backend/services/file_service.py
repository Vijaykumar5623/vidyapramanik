"""
File service for VidyaPramanik
Handles file uploads, processing, and Cloudflare R2 storage
"""

import os
import hashlib
import uuid
from typing import Dict, Any, Optional
from fastapi import UploadFile
import boto3
from botocore.exceptions import ClientError
import structlog

from core.config import settings
from core.exceptions import FileProcessingError

logger = structlog.get_logger()


class FileService:
    """Service for handling file operations"""
    
    def __init__(self):
        self.r2_client = self._init_r2_client()
        self.bucket_name = settings.R2_BUCKET_NAME
        self.max_file_size = settings.MAX_FILE_SIZE
    
    def _init_r2_client(self):
        """Initialize Cloudflare R2 client"""
        try:
            return boto3.client(
                's3',
                endpoint_url=settings.R2_ENDPOINT_URL,
                aws_access_key_id=settings.R2_ACCESS_KEY_ID,
                aws_secret_access_key=settings.R2_SECRET_ACCESS_KEY,
                region_name='auto'
            )
        except Exception as e:
            logger.error("Failed to initialize R2 client", error=str(e))
            raise FileProcessingError("File storage initialization failed")
    
    async def process_upload(self, file: UploadFile) -> Dict[str, Any]:
        """
        Process uploaded file and store in R2
        
        Args:
            file: Uploaded file
            
        Returns:
            Dict containing file information
        """
        try:
            # Validate file
            await self._validate_file(file)
            
            # Read file content
            content = await file.read()
            
            # Calculate hash
            file_hash = hashlib.sha256(content).hexdigest()
            
            # Generate unique filename
            file_extension = self._get_file_extension(file.filename)
            unique_filename = f"{uuid.uuid4()}{file_extension}"
            
            # Store in R2
            r2_key = f"certificates/{unique_filename}"
            await self._store_in_r2(content, r2_key)
            
            # Generate local path for processing
            local_path = f"./data/uploads/{unique_filename}"
            os.makedirs(os.path.dirname(local_path), exist_ok=True)
            
            with open(local_path, "wb") as f:
                f.write(content)
            
            return {
                "filename": file.filename,
                "hash": file_hash,
                "size": len(content),
                "content_type": file.content_type,
                "r2_key": r2_key,
                "path": local_path,
                "extension": file_extension
            }
            
        except Exception as e:
            logger.error("File processing error", error=str(e))
            raise FileProcessingError(f"Failed to process file: {str(e)}")
    
    async def _validate_file(self, file: UploadFile):
        """Validate uploaded file"""
        if not file.filename:
            raise FileProcessingError("No filename provided")
        
        # Check file size
        content = await file.read()
        await file.seek(0)  # Reset file pointer
        
        if len(content) > self.max_file_size:
            raise FileProcessingError(f"File too large. Maximum size: {self.max_file_size} bytes")
        
        # Check file type
        allowed_types = [
            "application/pdf",
            "image/jpeg",
            "image/jpg", 
            "image/png",
            "image/webp",
            "image/bmp",
            "image/tiff"
        ]
        
        if file.content_type not in allowed_types:
            raise FileProcessingError(f"Unsupported file type: {file.content_type}")
    
    def _get_file_extension(self, filename: str) -> str:
        """Get file extension from filename"""
        if not filename:
            return ""
        
        _, ext = os.path.splitext(filename)
        return ext.lower()
    
    async def _store_in_r2(self, content: bytes, key: str):
        """Store file content in Cloudflare R2"""
        try:
            self.r2_client.put_object(
                Bucket=self.bucket_name,
                Key=key,
                Body=content,
                ContentType='application/octet-stream'
            )
            logger.info("File stored in R2", key=key)
        except ClientError as e:
            logger.error("R2 storage error", error=str(e))
            raise FileProcessingError("Failed to store file in cloud storage")
    
    async def get_file_from_r2(self, key: str) -> bytes:
        """Retrieve file content from R2"""
        try:
            response = self.r2_client.get_object(
                Bucket=self.bucket_name,
                Key=key
            )
            return response['Body'].read()
        except ClientError as e:
            logger.error("R2 retrieval error", key=key, error=str(e))
            raise FileProcessingError("Failed to retrieve file from cloud storage")
    
    async def delete_file_from_r2(self, key: str):
        """Delete file from R2"""
        try:
            self.r2_client.delete_object(
                Bucket=self.bucket_name,
                Key=key
            )
            logger.info("File deleted from R2", key=key)
        except ClientError as e:
            logger.error("R2 deletion error", key=key, error=str(e))
            raise FileProcessingError("Failed to delete file from cloud storage")
