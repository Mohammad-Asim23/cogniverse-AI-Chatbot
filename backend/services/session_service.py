import uuid
from typing import List, Optional, Dict, Any
from sqlalchemy import select, update, delete, desc
from sqlalchemy.ext.asyncio import AsyncSession
from database.db import get_session
from database.models import ChatSession, ConversationHistory
from datetime import datetime


class SessionService:
    """
    Manage chat sessions for Cogniverse v2.
    Supports multiple chat threads per user.
    """
    
    def __init__(self):
        pass
    
    async def create_session(
        self,
        user_id: str,
        model: str,
        role: str,
        name: str = "New Chat"
    ) -> Dict[str, Any]:
        """
        Create a new chat session.
        Auto-creates when user starts chatting or switches role/model.
        """
        session_id = str(uuid.uuid4())
        
        async with get_session() as db:
            session = ChatSession(
                id=session_id,
                user_id=user_id,
                name=name,
                model=model,
                role=role,
                is_active=True,
                message_count=0
            )
            
            db.add(session)
            await db.commit()
            await db.refresh(session)
            
            return self._session_to_dict(session)
    
    async def get_session(self, session_id: str) -> Optional[Dict[str, Any]]:
        """Get a specific chat session by ID."""
        async with get_session() as db:
            result = await db.execute(
                select(ChatSession).where(ChatSession.id == session_id)
            )
            session = result.scalar_one_or_none()
            
            if session:
                return self._session_to_dict(session)
            return None
    
    async def list_sessions(
        self,
        user_id: str,
        limit: int = 50,
        include_inactive: bool = False
    ) -> List[Dict[str, Any]]:
        """
        List all chat sessions for a user.
        Returns most recent first.
        """
        async with get_session() as db:
            query = select(ChatSession).where(ChatSession.user_id == user_id)
            
            if not include_inactive:
                query = query.where(ChatSession.is_active == True)
            
            query = query.order_by(desc(ChatSession.updated_at)).limit(limit)
            
            result = await db.execute(query)
            sessions = result.scalars().all()
            
            return [self._session_to_dict(s) for s in sessions]
    
    async def update_session(
        self,
        session_id: str,
        name: Optional[str] = None,
        is_active: Optional[bool] = None,
        meta_data: Optional[Dict] = None
    ) -> Optional[Dict[str, Any]]:
        """Update chat session details."""
        async with get_session() as db:
            updates = {}
            
            if name is not None:
                updates["name"] = name
            if is_active is not None:
                updates["is_active"] = is_active
            if meta_data is not None:
                updates["meta_data"] = meta_data
            
            if updates:
                updates["updated_at"] = datetime.utcnow()
                
                await db.execute(
                    update(ChatSession)
                    .where(ChatSession.id == session_id)
                    .values(**updates)
                )
                await db.commit()
            
            return await self.get_session(session_id)
    
    async def delete_session(self, session_id: str) -> bool:
        """
        Delete a chat session and all its messages.
        """
        async with get_session() as db:
            # Delete associated conversation history
            await db.execute(
                delete(ConversationHistory).where(
                    ConversationHistory.chat_session_id == session_id
                )
            )
            
            # Delete session
            result = await db.execute(
                delete(ChatSession).where(ChatSession.id == session_id)
            )
            
            await db.commit()
            return result.rowcount > 0
    
    async def increment_message_count(self, session_id: str):
        """Increment message count for a session."""
        async with get_session() as db:
            await db.execute(
                update(ChatSession)
                .where(ChatSession.id == session_id)
                .values(
                    message_count=ChatSession.message_count + 1,
                    updated_at=datetime.utcnow()
                )
            )
            await db.commit()
    
    async def get_session_messages(
        self,
        session_id: str,
        limit: int = 100
    ) -> List[Dict[str, Any]]:
        """
        Get all messages for a specific chat session.
        """
        async with get_session() as db:
            result = await db.execute(
                select(ConversationHistory)
                .where(ConversationHistory.chat_session_id == session_id)
                .order_by(ConversationHistory.timestamp)
                .limit(limit)
            )
            
            messages = result.scalars().all()
            
            return [
                {
                    "id": msg.id,
                    "query": msg.query,
                    "answer": msg.answer,
                    "timestamp": msg.timestamp.isoformat(),
                    "meta_data": msg.meta_data
                }
                for msg in messages
            ]
    
    async def get_or_create_session(
        self,
        user_id: str,
        model: str,
        role: str,
        session_id: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Get existing session or create new one.
        Used when user starts chatting.
        """
        if session_id:
            session = await self.get_session(session_id)
            if session:
                # Check if model/role changed
                if session["model"] != model or session["role"] != role:
                    # Create new session on model/role switch
                    return await self.create_session(user_id, model, role)
                return session
        
        # Create new session
        return await self.create_session(user_id, model, role)
    
    async def should_create_new_session(
        self,
        current_session_id: Optional[str],
        new_model: str,
        new_role: str
    ) -> bool:
        """
        Determine if a new chat session should be created.
        Returns True if model or role changed.
        """
        if not current_session_id:
            return True
        
        session = await self.get_session(current_session_id)
        if not session:
            return True
        
        # Create new session if model or role changed
        return session["model"] != new_model or session["role"] != new_role
    
    def _session_to_dict(self, session: ChatSession) -> Dict[str, Any]:
        """Convert ChatSession model to dictionary."""
        return {
            "id": session.id,
            "user_id": session.user_id,
            "name": session.name,
            "model": session.model,
            "role": session.role,
            "created_at": session.created_at.isoformat(),
            "updated_at": session.updated_at.isoformat(),
            "is_active": session.is_active,
            "message_count": session.message_count,
            "meta_data": session.meta_data
        }

