"""
Custom exceptions for VidyaPramanik
"""

from typing import Optional


class VidyaPramanikException(Exception):
    """Base exception for VidyaPramanik"""
    
    def __init__(
        self,
        message: str,
        status_code: int = 500,
        code: Optional[str] = None
    ):
        self.message = message
        self.status_code = status_code
        self.code = code or "VIDYAPRAMANIK_ERROR"
        super().__init__(self.message)


class VerificationError(VidyaPramanikException):
    """Verification related errors"""
    
    def __init__(self, message: str, code: Optional[str] = None):
        super().__init__(message, 400, code or "VERIFICATION_ERROR")


class FileProcessingError(VidyaPramanikException):
    """File processing related errors"""
    
    def __init__(self, message: str, code: Optional[str] = None):
        super().__init__(message, 400, code or "FILE_PROCESSING_ERROR")


class BlockchainError(VidyaPramanikException):
    """Blockchain related errors"""
    
    def __init__(self, message: str, code: Optional[str] = None):
        super().__init__(message, 500, code or "BLOCKCHAIN_ERROR")


class MLServiceError(VidyaPramanikException):
    """ML service related errors"""
    
    def __init__(self, message: str, code: Optional[str] = None):
        super().__init__(message, 500, code or "ML_SERVICE_ERROR")


class AuthenticationError(VidyaPramanikException):
    """Authentication related errors"""
    
    def __init__(self, message: str, code: Optional[str] = None):
        super().__init__(message, 401, code or "AUTHENTICATION_ERROR")


class AuthorizationError(VidyaPramanikException):
    """Authorization related errors"""
    
    def __init__(self, message: str, code: Optional[str] = None):
        super().__init__(message, 403, code or "AUTHORIZATION_ERROR")


class NotFoundError(VidyaPramanikException):
    """Resource not found errors"""
    
    def __init__(self, message: str, code: Optional[str] = None):
        super().__init__(message, 404, code or "NOT_FOUND_ERROR")
