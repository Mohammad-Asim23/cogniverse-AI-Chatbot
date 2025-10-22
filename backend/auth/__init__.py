"""
Authentication module for Cogniverse v3.0
Handles user registration, login, JWT tokens, and security.
"""

from database.models import User, Organization, APIKey
from auth.security import get_password_hash, verify_password, create_access_token, verify_token
from auth.service import AuthService
from auth.dependencies import get_current_user, get_current_active_user

__all__ = [
    "User",
    "Organization",
    "APIKey",
    "get_password_hash",
    "verify_password",
    "create_access_token",
    "verify_token",
    "AuthService",
    "get_current_user",
    "get_current_active_user",
]

