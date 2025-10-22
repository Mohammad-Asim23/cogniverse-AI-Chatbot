"""
Authentication service with business logic.
Week 1: Authentication & Security
"""

from typing import Optional, List
from datetime import datetime, timedelta
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from fastapi import HTTPException, status
import uuid

from database.models import User, Organization, APIKey
from auth.security import (
    get_password_hash,
    verify_password,
    create_access_token,
    create_refresh_token,
    verify_token,
    generate_api_key,
    create_password_reset_token,
    verify_password_reset_token
)
from auth.schemas import (
    UserCreate,
    UserUpdate,
    UserResponse,
    Token,
    OrganizationCreate,
    OrganizationResponse,
    APIKeyCreate,
    APIKeyResponse,
    APIKeyInfo
)


class AuthService:
    """Service for authentication operations."""
    
    def __init__(self, db: AsyncSession):
        self.db = db
    
    # ============================================
    # User Management
    # ============================================
    
    async def create_user(self, user_data: UserCreate, organization_id: Optional[str] = None) -> User:
        """
        Create a new user.
        
        Args:
            user_data: User registration data
            organization_id: Optional organization to assign user to
            
        Returns:
            Created user
            
        Raises:
            HTTPException: If email or username already exists
        """
        # Check if email exists
        result = await self.db.execute(
            select(User).where(User.email == user_data.email)
        )
        if result.scalar_one_or_none():
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Email already registered"
            )
        
        # Check if username exists
        result = await self.db.execute(
            select(User).where(User.username == user_data.username)
        )
        if result.scalar_one_or_none():
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Username already taken"
            )
        
        # Create user
        user = User(
            id=str(uuid.uuid4()),
            email=user_data.email,
            username=user_data.username,
            full_name=user_data.full_name,
            hashed_password=get_password_hash(user_data.password),
            organization_id=organization_id,
            is_active=True,
            is_verified=False,
            is_superuser=False
        )
        
        self.db.add(user)
        await self.db.commit()
        await self.db.refresh(user)
        
        return user
    
    async def authenticate_user(self, email: str, password: str) -> Optional[User]:
        """
        Authenticate user with email and password.
        
        Args:
            email: User email
            password: User password
            
        Returns:
            User if authenticated, None otherwise
        """
        result = await self.db.execute(
            select(User).where(User.email == email)
        )
        user = result.scalar_one_or_none()
        
        if not user:
            return None
        
        if not verify_password(password, user.hashed_password):
            return None
        
        if not user.is_active:
            return None
        
        # Update last login
        user.last_login = datetime.utcnow()
        await self.db.commit()
        
        return user
    
    async def get_user_by_id(self, user_id: str) -> Optional[User]:
        """Get user by ID."""
        result = await self.db.execute(
            select(User).where(User.id == user_id)
        )
        return result.scalar_one_or_none()
    
    async def get_user_by_email(self, email: str) -> Optional[User]:
        """Get user by email."""
        result = await self.db.execute(
            select(User).where(User.email == email)
        )
        return result.scalar_one_or_none()
    
    async def update_user(self, user_id: str, user_data: UserUpdate) -> Optional[User]:
        """
        Update user profile.
        
        Args:
            user_id: User ID
            user_data: Updated user data
            
        Returns:
            Updated user or None if not found
        """
        user = await self.get_user_by_id(user_id)
        if not user:
            return None
        
        if user_data.full_name is not None:
            user.full_name = user_data.full_name
        
        if user_data.preferences is not None:
            user.preferences = user_data.preferences
        
        user.updated_at = datetime.utcnow()
        
        await self.db.commit()
        await self.db.refresh(user)
        
        return user
    
    async def change_password(self, user_id: str, old_password: str, new_password: str) -> bool:
        """
        Change user password.
        
        Args:
            user_id: User ID
            old_password: Current password
            new_password: New password
            
        Returns:
            True if successful, False otherwise
        """
        user = await self.get_user_by_id(user_id)
        if not user:
            return False
        
        if not verify_password(old_password, user.hashed_password):
            return False
        
        user.hashed_password = get_password_hash(new_password)
        user.updated_at = datetime.utcnow()
        
        await self.db.commit()
        
        return True
    
    async def reset_password(self, email: str) -> str:
        """
        Generate password reset token.
        
        Args:
            email: User email
            
        Returns:
            Password reset token
            
        Raises:
            HTTPException: If user not found
        """
        user = await self.get_user_by_email(email)
        if not user:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="User not found"
            )
        
        return create_password_reset_token(email)
    
    async def confirm_password_reset(self, token: str, new_password: str) -> bool:
        """
        Confirm password reset with token.
        
        Args:
            token: Reset token
            new_password: New password
            
        Returns:
            True if successful, False otherwise
        """
        email = verify_password_reset_token(token)
        if not email:
            return False
        
        user = await self.get_user_by_email(email)
        if not user:
            return False
        
        user.hashed_password = get_password_hash(new_password)
        user.updated_at = datetime.utcnow()
        
        await self.db.commit()
        
        return True
    
    # ============================================
    # Token Management
    # ============================================
    
    async def create_tokens(self, user: User) -> Token:
        """
        Create access and refresh tokens for user.
        
        Args:
            user: User object
            
        Returns:
            Token response with access and refresh tokens
        """
        access_token = create_access_token(data={"sub": user.id, "email": user.email})
        refresh_token = create_refresh_token(data={"sub": user.id})
        
        from config import settings
        
        return Token(
            access_token=access_token,
            refresh_token=refresh_token,
            token_type="bearer",
            expires_in=settings.jwt_access_token_expire_minutes * 60
        )
    
    async def refresh_access_token(self, refresh_token: str) -> Optional[Token]:
        """
        Refresh access token using refresh token.
        
        Args:
            refresh_token: Refresh token
            
        Returns:
            New token pair or None if invalid
        """
        payload = verify_token(refresh_token, token_type="refresh")
        if not payload:
            return None
        
        user_id = payload.get("sub")
        if not user_id:
            return None
        
        user = await self.get_user_by_id(user_id)
        if not user or not user.is_active:
            return None
        
        return await self.create_tokens(user)
    
    # ============================================
    # Organization Management
    # ============================================
    
    async def create_organization(self, org_data: OrganizationCreate) -> Organization:
        """
        Create a new organization.
        
        Args:
            org_data: Organization data
            
        Returns:
            Created organization
            
        Raises:
            HTTPException: If name already exists
        """
        # Check if name exists
        result = await self.db.execute(
            select(Organization).where(Organization.name == org_data.name)
        )
        if result.scalar_one_or_none():
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Organization name already exists"
            )
        
        org = Organization(
            id=str(uuid.uuid4()),
            name=org_data.name,
            description=org_data.description,
            is_active=True,
            plan="free"
        )
        
        self.db.add(org)
        await self.db.commit()
        await self.db.refresh(org)
        
        return org
    
    async def get_organization(self, org_id: str) -> Optional[Organization]:
        """Get organization by ID."""
        result = await self.db.execute(
            select(Organization).where(Organization.id == org_id)
        )
        return result.scalar_one_or_none()
    
    # ============================================
    # API Key Management
    # ============================================
    
    async def create_api_key(self, user_id: str, key_data: APIKeyCreate) -> tuple[APIKey, str]:
        """
        Create API key for user.
        
        Args:
            user_id: User ID
            key_data: API key data
            
        Returns:
            Tuple of (APIKey object, plain key string)
        """
        # Generate API key
        plain_key = generate_api_key()
        key_hash = get_password_hash(plain_key)
        
        # Calculate expiration
        expires_at = None
        if key_data.expires_in_days:
            expires_at = datetime.utcnow() + timedelta(days=key_data.expires_in_days)
        
        api_key = APIKey(
            id=str(uuid.uuid4()),
            user_id=user_id,
            key_hash=key_hash,
            name=key_data.name,
            is_active=True,
            rate_limit=key_data.rate_limit or 100,
            scopes=key_data.scopes,
            expires_at=expires_at
        )
        
        self.db.add(api_key)
        await self.db.commit()
        await self.db.refresh(api_key)
        
        return api_key, plain_key
    
    async def get_api_keys(self, user_id: str) -> List[APIKey]:
        """Get all API keys for user."""
        result = await self.db.execute(
            select(APIKey).where(APIKey.user_id == user_id)
        )
        return list(result.scalars().all())
    
    async def revoke_api_key(self, key_id: str, user_id: str) -> bool:
        """
        Revoke (deactivate) API key.
        
        Args:
            key_id: API key ID
            user_id: User ID (for authorization)
            
        Returns:
            True if successful, False otherwise
        """
        result = await self.db.execute(
            select(APIKey).where(APIKey.id == key_id, APIKey.user_id == user_id)
        )
        api_key = result.scalar_one_or_none()
        
        if not api_key:
            return False
        
        api_key.is_active = False
        await self.db.commit()
        
        return True

