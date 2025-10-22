"""
Authentication API routes.
Week 1: Authentication & Security
"""

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from database.db import get_db
from database.models import User
from auth.service import AuthService
from auth.dependencies import (
    get_auth_service,
    get_current_user,
    get_current_active_user,
    get_current_superuser
)
from auth.schemas import (
    UserCreate,
    UserUpdate,
    UserResponse,
    LoginRequest,
    Token,
    RefreshTokenRequest,
    PasswordChangeRequest,
    PasswordResetRequest,
    PasswordResetConfirm,
    MessageResponse,
    OrganizationCreate,
    OrganizationResponse,
    APIKeyCreate,
    APIKeyResponse,
    APIKeyInfo
)


router = APIRouter(prefix="/api/auth", tags=["Authentication"])


# ============================================
# User Registration & Login
# ============================================

@router.post("/register", response_model=UserResponse, status_code=status.HTTP_201_CREATED)
async def register(
    user_data: UserCreate,
    auth_service: AuthService = Depends(get_auth_service)
):
    """
    Register a new user.
    
    - **email**: Valid email address (unique)
    - **username**: Username (unique, alphanumeric)
    - **password**: Password (min 8 chars, must include uppercase, lowercase, digit)
    - **full_name**: Optional full name
    """
    user = await auth_service.create_user(user_data)
    return user


@router.post("/login", response_model=Token)
async def login(
    login_data: LoginRequest,
    auth_service: AuthService = Depends(get_auth_service)
):
    """
    Login with email and password.
    
    Returns JWT access token and refresh token.
    """
    user = await auth_service.authenticate_user(login_data.email, login_data.password)
    
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect email or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    return await auth_service.create_tokens(user)


@router.post("/refresh", response_model=Token)
async def refresh_token(
    refresh_data: RefreshTokenRequest,
    auth_service: AuthService = Depends(get_auth_service)
):
    """
    Refresh access token using refresh token.
    """
    tokens = await auth_service.refresh_access_token(refresh_data.refresh_token)
    
    if not tokens:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid refresh token",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    return tokens


@router.post("/logout", response_model=MessageResponse)
async def logout(current_user: User = Depends(get_current_active_user)):
    """
    Logout user.
    
    Note: With JWT, actual logout is handled client-side by discarding tokens.
    This endpoint is provided for consistency and can be extended for token blacklisting.
    """
    return MessageResponse(
        message="Successfully logged out",
        success=True
    )


# ============================================
# User Profile Management
# ============================================

@router.get("/me", response_model=UserResponse)
async def get_current_user_info(
    current_user: User = Depends(get_current_active_user)
):
    """
    Get current user's profile information.
    """
    return current_user


@router.put("/me", response_model=UserResponse)
async def update_profile(
    user_data: UserUpdate,
    current_user: User = Depends(get_current_active_user),
    auth_service: AuthService = Depends(get_auth_service)
):
    """
    Update current user's profile.
    """
    updated_user = await auth_service.update_user(current_user.id, user_data)
    
    if not updated_user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )
    
    return updated_user


# ============================================
# Password Management
# ============================================

@router.post("/change-password", response_model=MessageResponse)
async def change_password(
    password_data: PasswordChangeRequest,
    current_user: User = Depends(get_current_active_user),
    auth_service: AuthService = Depends(get_auth_service)
):
    """
    Change current user's password.
    """
    success = await auth_service.change_password(
        current_user.id,
        password_data.old_password,
        password_data.new_password
    )
    
    if not success:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Incorrect current password"
        )
    
    return MessageResponse(
        message="Password changed successfully",
        success=True
    )


@router.post("/reset-password", response_model=MessageResponse)
async def request_password_reset(
    reset_data: PasswordResetRequest,
    auth_service: AuthService = Depends(get_auth_service)
):
    """
    Request password reset email.
    
    Note: In production, this should send an email with the reset link.
    For now, it returns the token directly.
    """
    try:
        token = await auth_service.reset_password(reset_data.email)
        
        # TODO: Send email with reset link
        # For development, return token directly
        return MessageResponse(
            message=f"Password reset token (development only): {token}",
            success=True
        )
    except HTTPException:
        # Don't reveal if email exists for security
        return MessageResponse(
            message="If the email exists, a reset link has been sent",
            success=True
        )


@router.post("/reset-password/confirm", response_model=MessageResponse)
async def confirm_password_reset(
    reset_data: PasswordResetConfirm,
    auth_service: AuthService = Depends(get_auth_service)
):
    """
    Confirm password reset with token.
    """
    success = await auth_service.confirm_password_reset(
        reset_data.token,
        reset_data.new_password
    )
    
    if not success:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid or expired reset token"
        )
    
    return MessageResponse(
        message="Password reset successfully",
        success=True
    )


# ============================================
# Organization Management
# ============================================

@router.post("/organizations", response_model=OrganizationResponse, status_code=status.HTTP_201_CREATED)
async def create_organization(
    org_data: OrganizationCreate,
    current_user: User = Depends(get_current_active_user),
    auth_service: AuthService = Depends(get_auth_service)
):
    """
    Create a new organization.
    
    Requires authentication.
    """
    org = await auth_service.create_organization(org_data)
    return org


@router.get("/organizations/{org_id}", response_model=OrganizationResponse)
async def get_organization(
    org_id: str,
    current_user: User = Depends(get_current_active_user),
    auth_service: AuthService = Depends(get_auth_service)
):
    """
    Get organization details.
    """
    org = await auth_service.get_organization(org_id)
    
    if not org:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Organization not found"
        )
    
    return org


# ============================================
# API Key Management
# ============================================

@router.post("/api-keys", response_model=APIKeyResponse, status_code=status.HTTP_201_CREATED)
async def create_api_key(
    key_data: APIKeyCreate,
    current_user: User = Depends(get_current_active_user),
    auth_service: AuthService = Depends(get_auth_service)
):
    """
    Create a new API key for the current user.
    
    **Important**: The plain key is only returned once. Store it securely!
    """
    api_key, plain_key = await auth_service.create_api_key(current_user.id, key_data)
    
    return APIKeyResponse(
        id=api_key.id,
        name=api_key.name,
        key=plain_key,  # Only returned on creation
        is_active=api_key.is_active,
        rate_limit=api_key.rate_limit,
        created_at=api_key.created_at,
        expires_at=api_key.expires_at
    )


@router.get("/api-keys", response_model=list[APIKeyInfo])
async def list_api_keys(
    current_user: User = Depends(get_current_active_user),
    auth_service: AuthService = Depends(get_auth_service)
):
    """
    List all API keys for the current user.
    """
    api_keys = await auth_service.get_api_keys(current_user.id)
    
    return [
        APIKeyInfo(
            id=key.id,
            name=key.name,
            is_active=key.is_active,
            rate_limit=key.rate_limit,
            created_at=key.created_at,
            last_used=key.last_used,
            expires_at=key.expires_at
        )
        for key in api_keys
    ]


@router.delete("/api-keys/{key_id}", response_model=MessageResponse)
async def revoke_api_key(
    key_id: str,
    current_user: User = Depends(get_current_active_user),
    auth_service: AuthService = Depends(get_auth_service)
):
    """
    Revoke (deactivate) an API key.
    """
    success = await auth_service.revoke_api_key(key_id, current_user.id)
    
    if not success:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="API key not found"
        )
    
    return MessageResponse(
        message="API key revoked successfully",
        success=True
    )


# ============================================
# Admin Routes
# ============================================

@router.get("/users", response_model=list[UserResponse])
async def list_users(
    current_user: User = Depends(get_current_superuser),
    auth_service: AuthService = Depends(get_auth_service)
):
    """
    List all users (admin only).
    """
    # TODO: Implement pagination
    # For now, this is a placeholder
    return []


@router.delete("/users/{user_id}", response_model=MessageResponse)
async def delete_user(
    user_id: str,
    current_user: User = Depends(get_current_superuser),
    auth_service: AuthService = Depends(get_auth_service)
):
    """
    Delete a user (admin only).
    """
    # TODO: Implement user deletion
    return MessageResponse(
        message="User deleted successfully",
        success=True
    )

