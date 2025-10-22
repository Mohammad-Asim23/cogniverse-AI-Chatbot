from typing import List, Dict, Any


class ContextService:
    """
    MCP-inspired Context Service for managing and merging different context layers.
    """
    
    def __init__(self):
        self.system_context = self._get_system_context()
    
    def _get_system_context(self) -> str:
        """Get system-level context and instructions."""
        return """System: You are Cogniverse, a context-aware RAG assistant.
Your purpose is to provide accurate, well-sourced answers based on the documents and context provided.
Always prioritize accuracy over speculation."""
    
    async def build_user_context(
        self,
        user_id: str,
        session_id: str
    ) -> Dict[str, Any]:
        """
        Build user-specific context.
        """
        # In v1, this is simplified. In future versions, we can add:
        # - User preferences
        # - User role
        # - Historical interactions
        return {
            "user_id": user_id,
            "session_id": session_id,
            "preferences": {}
        }
    
    def build_document_context(
        self,
        retrieved_docs: List[Dict[str, Any]]
    ) -> str:
        """
        Build context from retrieved documents.
        """
        if not retrieved_docs:
            return "No relevant documents found."
        
        context_parts = []
        for i, doc in enumerate(retrieved_docs, 1):
            context_parts.append(
                f"[Document {i}: {doc['document_name']} (relevance: {doc['score']:.2f})]\n"
                f"{doc['content']}\n"
            )
        
        return "\n".join(context_parts)
    
    def merge_contexts(
        self,
        user_context: Dict[str, Any],
        document_context: str,
        memory_context: List[Dict[str, str]],
        query: str
    ) -> str:
        """
        Merge all context layers into a single comprehensive context.
        """
        context_parts = [self.system_context]
        
        # Add user context
        if user_context:
            context_parts.append(f"\nUser: {user_context['user_id']}")
        
        # Add memory context (recent conversation)
        if memory_context:
            context_parts.append("\nRecent Conversation:")
            for item in memory_context[-3:]:  # Last 3 interactions
                context_parts.append(f"Q: {item['query']}")
                context_parts.append(f"A: {item['answer'][:200]}...")
        
        # Add document context
        context_parts.append("\nRelevant Documents:")
        context_parts.append(document_context)
        
        return "\n".join(context_parts)

