"""
Authentication service for VidyaPramanik
Handles JWT authentication and institution authorization
"""

import jwt
from typing import Optional
from datetime import datetime, timedelta
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
import structlog

from core.config import settings
from core.exceptions import AuthenticationError, AuthorizationError
from models.institution import Institution

logger = structlog.get_logger()


class AuthService:
    """Service for authentication and authorization"""
    
    def __init__(self, db: AsyncSession = None):
        self.db = db
        self.secret_key = settings.JWT_SECRET
        self.algorithm = "HS256"
    
    async def verify_institution_token(self, token: Optional[str] = None) -> Institution:
        """
        Verify institution authentication token
        
        Args:
            token: JWT token (optional, can be extracted from request)
            
        Returns:
            Institution object
            
        Raises:
            AuthenticationError: If token is invalid
            AuthorizationError: If institution is not authorized
        """
        try:
            if not token:
                raise AuthenticationError("No authentication token provided")
            
            # Decode JWT token
            payload = jwt.decode(token, self.secret_key, algorithms=[self.algorithm])
            
            # Extract institution ID
            institution_id = payload.get("institution_id")
            if not institution_id:
                raise AuthenticationError("Invalid token: missing institution_id")
            
            # Get institution from database
            if not self.db:
                raise AuthenticationError("Database connection not available")
            
            result = await self.db.execute(
                select(Institution).where(Institution.id == institution_id)
            )
            institution = result.scalar_one_or_none()
            
            if not institution:
                raise AuthenticationError("Institution not found")
            
            if not institution.is_active:
                raise AuthorizationError("Institution account is inactive")
            
            if not institution.is_verified:
                raise AuthorizationError("Institution is not verified")
            
            logger.info("Institution authenticated", institution_id=institution_id)
            return institution
            
        except jwt.ExpiredSignatureError:
            raise AuthenticationError("Token has expired")
        except jwt.InvalidTokenError:
            raise AuthenticationError("Invalid token")
        except Exception as e:
            logger.error("Authentication failed", error=str(e))
            raise AuthenticationError(f"Authentication failed: {str(e)}")
    
    def create_institution_token(self, institution: Institution) -> str:
        """
        Create JWT token for institution
        
        Args:
            institution: Institution object
            
        Returns:
            JWT token string
        """
        try:
            payload = {
                "institution_id": str(institution.id),
                "institution_code": institution.institution_code,
                "name": institution.name,
                "iat": datetime.utcnow(),
                "exp": datetime.utcnow() + timedelta(days=30)  # 30 days expiry
            }
            
            token = jwt.encode(payload, self.secret_key, algorithm=self.algorithm)
            
            logger.info("Token created for institution", institution_id=institution.id)
            return token
            
        except Exception as e:
            logger.error("Token creation failed", error=str(e))
            raise AuthenticationError(f"Token creation failed: {str(e)}")
    
    async def verify_api_key(self, api_key: str) -> Institution:
        """
        Verify institution API key
        
        Args:
            api_key: API key string
            
        Returns:
            Institution object
            
        Raises:
            AuthenticationError: If API key is invalid
        """
        try:
            if not self.db:
                raise AuthenticationError("Database connection not available")
            
            result = await self.db.execute(
                select(Institution).where(Institution.api_key == api_key)
            )
            institution = result.scalar_one_or_none()
            
            if not institution:
                raise AuthenticationError("Invalid API key")
            
            if not institution.is_active:
                raise AuthorizationError("Institution account is inactive")
            
            logger.info("API key verified", institution_id=institution.id)
            return institution
            
        except Exception as e:
            logger.error("API key verification failed", error=str(e))
            raise AuthenticationError(f"API key verification failed: {str(e)}")
    
    def generate_api_key(self) -> str:
        """
        Generate a new API key
        
        Returns:
            API key string
        """
        import secrets
        return secrets.token_urlsafe(32)
    
    async def create_institution_auth(
        self,
        institution_code: str,
        name: str,
        email: str
    ) -> Dict[str, str]:
        """
        Create authentication credentials for new institution
        
        Args:
            institution_code: Institution code
            name: Institution name
            email: Institution email
            
        Returns:
            Dict containing API key and JWT token
        """
        try:
            if not self.db:
                raise AuthenticationError("Database connection not available")
            
            # Generate API key
            api_key = self.generate_api_key()
            
            # Create institution
            institution = Institution(
                institution_code=institution_code,
                name=name,
                email=email,
                api_key=api_key,
                is_active=True,
                is_verified=False  # Requires manual verification
            )
            
            self.db.add(institution)
            await self.db.commit()
            await self.db.refresh(institution)
            
            # Create JWT token
            token = self.create_institution_token(institution)
            
            logger.info("Institution auth created", institution_id=institution.id)
            
            return {
                "api_key": api_key,
                "token": token,
                "institution_id": str(institution.id)
            }
            
        except Exception as e:
            await self.db.rollback()
            logger.error("Institution auth creation failed", error=str(e))
            raise AuthenticationError(f"Institution auth creation failed: {str(e)}")
