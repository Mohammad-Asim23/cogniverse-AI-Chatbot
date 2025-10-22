from sqlalchemy import Column, String, Integer, Float, DateTime, Text, JSON, Boolean, ForeignKey
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from database.db import Base


# ============================================
# WEEK 1: Authentication Models (v3.0)
# ============================================

class User(Base):
    """User model for authentication and authorization."""
    __tablename__ = "users"
    
    id = Column(String, primary_key=True, index=True)  # UUID
    email = Column(String, unique=True, index=True, nullable=False)
    username = Column(String, unique=True, index=True, nullable=False)
    hashed_password = Column(String, nullable=False)
    full_name = Column(String, nullable=True)
    
    # Organization relationship
    organization_id = Column(String, ForeignKey("organizations.id"), nullable=True)
    
    # User status
    is_active = Column(Boolean, default=True)
    is_verified = Column(Boolean, default=False)
    is_superuser = Column(Boolean, default=False)
    
    # Timestamps
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())
    last_login = Column(DateTime(timezone=True), nullable=True)
    
    # Preferences and metadata
    preferences = Column(JSON, nullable=True)
    meta_data = Column(JSON, nullable=True)
    
    # Relationships
    # organization = relationship("Organization", back_populates="users")


class Organization(Base):
    """Organization model for multi-tenancy."""
    __tablename__ = "organizations"
    
    id = Column(String, primary_key=True, index=True)  # UUID
    name = Column(String, unique=True, index=True, nullable=False)
    description = Column(Text, nullable=True)
    
    # Organization status
    is_active = Column(Boolean, default=True)
    plan = Column(String, default="free")  # free, pro, enterprise
    
    # Timestamps
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())
    
    # Settings
    settings = Column(JSON, nullable=True)
    meta_data = Column(JSON, nullable=True)
    
    # Relationships
    # users = relationship("User", back_populates="organization")


class APIKey(Base):
    """API keys for programmatic access."""
    __tablename__ = "api_keys"
    
    id = Column(String, primary_key=True, index=True)  # UUID
    user_id = Column(String, ForeignKey("users.id"), nullable=False)
    key_hash = Column(String, unique=True, index=True, nullable=False)
    name = Column(String, nullable=False)  # Human-readable name
    
    # API key settings
    is_active = Column(Boolean, default=True)
    rate_limit = Column(Integer, default=100)  # Requests per hour
    
    # Timestamps
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    last_used = Column(DateTime(timezone=True), nullable=True)
    expires_at = Column(DateTime(timezone=True), nullable=True)
    
    # Permissions
    scopes = Column(JSON, nullable=True)  # List of allowed operations
    meta_data = Column(JSON, nullable=True)


# ============================================
# v2.0 Models
# ============================================

class ChatSession(Base):
    """Store chat sessions for multi-chat support (v2.0)."""
    __tablename__ = "chat_sessions"
    
    id = Column(String, primary_key=True, index=True)  # UUID
    user_id = Column(String, index=True)
    name = Column(String, default="New Chat")
    model = Column(String)  # Model used in this chat
    role = Column(String)   # Role used in this chat
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())
    is_active = Column(Boolean, default=True)
    message_count = Column(Integer, default=0)
    meta_data = Column(JSON, nullable=True)


class ConversationHistory(Base):
    """Store conversation history for memory."""
    __tablename__ = "conversation_history"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(String, index=True)
    session_id = Column(String, index=True)  # Links to ChatSession.id in v2
    chat_session_id = Column(String, index=True, nullable=True)  # Direct link to chat
    query = Column(Text)
    answer = Column(Text)
    timestamp = Column(DateTime(timezone=True), server_default=func.now())
    meta_data = Column(JSON, nullable=True)


class UserProfile(Base):
    """Store user profiles and preferences."""
    __tablename__ = "user_profiles"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(String, unique=True, index=True)
    preferences = Column(JSON, nullable=True)
    context_data = Column(JSON, nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())


class DocumentMetadata(Base):
    """Store document metadata."""
    __tablename__ = "document_metadata"
    
    id = Column(Integer, primary_key=True, index=True)
    document_id = Column(String, unique=True, index=True)
    filename = Column(String)
    file_path = Column(String)
    category = Column(String, nullable=True)
    chunk_count = Column(Integer)
    upload_timestamp = Column(DateTime(timezone=True), server_default=func.now())
    meta_data = Column(JSON, nullable=True)

