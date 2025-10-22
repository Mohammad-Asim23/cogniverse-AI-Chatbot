"""
Pydantic schemas for authentication requests and responses.
Week 1: Authentication & Security
"""

from pydantic import BaseModel, EmailStr, validator
from typing import Optional, Dict, Any
from datetime import datetime
from config import settings


# ============================================
# User Schemas
# ============================================

class UserBase(BaseModel):
    """Base user schema."""
    email: EmailStr
    username: str
    full_name: Optional[str] = None


class UserCreate(UserBase):
    """Schema for user registration."""
    password: str
    
    @validator('password')
    def validate_password(cls, v):
        if len(v) < settings.password_min_length:
            raise ValueError(f'Password must be at least {settings.password_min_length} characters')
        if not any(c.isupper() for c in v):
            raise ValueError('Password must contain at least one uppercase letter')
        if not any(c.islower() for c in v):
            raise ValueError('Password must contain at least one lowercase letter')
        if not any(c.isdigit() for c in v):
            raise ValueError('Password must contain at least one digit')
        return v
    
    @validator('username')
    def validate_username(cls, v):
        if len(v) < 3:
            raise ValueError('Username must be at least 3 characters')
        if not v.isalnum() and '_' not in v:
            raise ValueError('Username can only contain letters, numbers, and underscores')
        return v


class UserUpdate(BaseModel):
    """Schema for user profile updates."""
    full_name: Optional[str] = None
    preferences: Optional[Dict[str, Any]] = None


class UserResponse(UserBase):
    """Schema for user response (no password)."""
    id: str
    is_active: bool
    is_verified: bool
    is_superuser: bool
    created_at: datetime
    last_login: Optional[datetime] = None
    organization_id: Optional[str] = None
    
    class Config:
        from_attributes = True


class UserInDB(UserResponse):
    """User schema with hashed password (internal use)."""
    hashed_password: str


# ============================================
# Authentication Schemas
# ============================================

class Token(BaseModel):
    """JWT token response."""
    access_token: str
    refresh_token: str
    token_type: str = "bearer"
    expires_in: int  # Seconds


class TokenData(BaseModel):
    """Data extracted from JWT token."""
    user_id: Optional[str] = None
    email: Optional[str] = None


class LoginRequest(BaseModel):
    """Login request schema."""
    email: EmailStr
    password: str


class RefreshTokenRequest(BaseModel):
    """Refresh token request."""
    refresh_token: str


class PasswordChangeRequest(BaseModel):
    """Password change request."""
    old_password: str
    new_password: str
    
    @validator('new_password')
    def validate_new_password(cls, v):
        if len(v) < settings.password_min_length:
            raise ValueError(f'Password must be at least {settings.password_min_length} characters')
        return v


class PasswordResetRequest(BaseModel):
    """Password reset request (forgot password)."""
    email: EmailStr


class PasswordResetConfirm(BaseModel):
    """Confirm password reset with token."""
    token: str
    new_password: str
    
    @validator('new_password')
    def validate_new_password(cls, v):
        if len(v) < settings.password_min_length:
            raise ValueError(f'Password must be at least {settings.password_min_length} characters')
        return v


# ============================================
# Organization Schemas
# ============================================

class OrganizationBase(BaseModel):
    """Base organization schema."""
    name: str
    description: Optional[str] = None


class OrganizationCreate(OrganizationBase):
    """Schema for organization creation."""
    pass


class OrganizationResponse(OrganizationBase):
    """Schema for organization response."""
    id: str
    is_active: bool
    plan: str
    created_at: datetime
    
    class Config:
        from_attributes = True


# ============================================
# API Key Schemas
# ============================================

class APIKeyCreate(BaseModel):
    """Schema for API key creation."""
    name: str
    rate_limit: Optional[int] = 100
    scopes: Optional[list[str]] = None
    expires_in_days: Optional[int] = None


class APIKeyResponse(BaseModel):
    """Schema for API key response."""
    id: str
    name: str
    key: str  # Only returned on creation
    is_active: bool
    rate_limit: int
    created_at: datetime
    expires_at: Optional[datetime] = None
    
    class Config:
        from_attributes = True


class APIKeyInfo(BaseModel):
    """Schema for API key info (without actual key)."""
    id: str
    name: str
    is_active: bool
    rate_limit: int
    created_at: datetime
    last_used: Optional[datetime] = None
    expires_at: Optional[datetime] = None
    
    class Config:
        from_attributes = True


# ============================================
# Response Schemas
# ============================================

class MessageResponse(BaseModel):
    """Generic message response."""
    message: str
    success: bool = True


class ErrorResponse(BaseModel):
    """Error response."""
    error: str
    detail: Optional[str] = None
    success: bool = False

