from typing import List, Dict
from sqlalchemy import select, delete
from sqlalchemy.ext.asyncio import AsyncSession
from database.db import AsyncSessionLocal
from database.models import ConversationHistory
from config import settings


class MemoryService:
    """Service for managing conversation memory and history."""
    
    async def store_interaction(
        self,
        user_id: str,
        session_id: str,
        query: str,
        answer: str,
        meta_data: Dict = None
    ):
        """
        Store a query-answer interaction in memory.
        v2.0: Also links to chat_session_id for chat history.
        """
        if not settings.enable_memory:
            return
        
        async with AsyncSessionLocal() as session:
            interaction = ConversationHistory(
                user_id=user_id,
                session_id=session_id,
                chat_session_id=session_id,  # v2.0: Link to chat session
                query=query,
                answer=answer,
                meta_data=meta_data
            )
            session.add(interaction)
            await session.commit()
    
    async def get_conversation_history(
        self,
        user_id: str,
        session_id: str,
        limit: int = None
    ) -> List[Dict[str, str]]:
        """
        Retrieve conversation history for a user session.
        """
        if not settings.enable_memory:
            return []
        
        limit = limit or settings.max_conversation_history
        
        async with AsyncSessionLocal() as session:
            stmt = (
                select(ConversationHistory)
                .where(
                    ConversationHistory.user_id == user_id,
                    ConversationHistory.session_id == session_id
                )
                .order_by(ConversationHistory.timestamp.desc())
                .limit(limit)
            )
            result = await session.execute(stmt)
            interactions = result.scalars().all()
            
            return [
                {
                    "query": interaction.query,
                    "answer": interaction.answer,
                    "timestamp": str(interaction.timestamp)
                }
                for interaction in reversed(interactions)  # Oldest first
            ]
    
    async def clear_conversation(self, user_id: str, session_id: str):
        """Clear conversation history for a session."""
        async with AsyncSessionLocal() as session:
            stmt = delete(ConversationHistory).where(
                ConversationHistory.user_id == user_id,
                ConversationHistory.session_id == session_id
            )
            await session.execute(stmt)
            await session.commit()

