from typing import Dict, Any, List, AsyncGenerator
import asyncio
from role_config.roles import get_role, get_role_system_prompt
from services.langchain_prompt_guard import PromptGuard, create_protected_prompt
import logging

logger = logging.getLogger(__name__)


class EnhancedQueryService:
    """
    Enhanced query service for Cogniverse v2.0.
    Handles role-based reasoning, contextual understanding, tool calling, and intelligent responses.
    """
    
    def __init__(self, llm_service, retrieval_service, context_service, memory_service):
        self.llm_service = llm_service
        self.retrieval_service = retrieval_service
        self.context_service = context_service
        self.memory_service = memory_service
    
    async def process_query(
        self,
        query: str,
        model: str,
        user_id: str,
        session_id: str,
        role: str = "general"
    ) -> Dict[str, Any]:
        """
        Process a query with enhanced v2.0 features.
        Now uses LangChain PromptGuard for stronger context protection.
        """
        # Get role configuration
        role_obj = get_role(role)
        role_config = {
            "system": role_obj.system_prompt,
            "style": role_obj.style,
            "name": role_obj.name
        }
        
        # 🛡️ SECURITY: Detect manipulation attempts
        manipulation_check = PromptGuard.detect_manipulation_attempt(query)
        if manipulation_check["is_manipulation"] and manipulation_check["confidence"] > 0.5:
            logger.warning(f"⚠️ Manipulation attempt detected: {manipulation_check['detected_patterns']}")
            # Log but still process - let the protected prompt handle it
        
        # Build user context
        user_context = await self.context_service.build_user_context(
            user_id=user_id,
            session_id=session_id
        )
        
        # Try to retrieve relevant documents (optional - may return empty)
        try:
            retrieved_docs = await self.retrieval_service.retrieve(
                query=query,
                top_k=3  # Reduced for v1.5 - less emphasis on documents
            )
        except Exception:
            retrieved_docs = []  # No documents is OK in v1.5
        
        # Build document context (empty if no documents)
        document_context = self.context_service.build_document_context(retrieved_docs) if retrieved_docs else ""
        
        # Get conversation memory
        memory_context = await self.memory_service.get_conversation_history(
            user_id=user_id,
            session_id=session_id,
            limit=5  # Last 5 interactions
        )
        
        # 🛡️ LANGCHAIN PROTECTION: Build protected prompt with LangChain
        # This uses LangChain's message structure for stronger protection
        protected_prompt = self._build_protected_langchain_prompt(
            query=query,
            role_name=role_obj.name,
            role_config=role_config,
            document_context=document_context,
            memory_context=memory_context
        )
        
        # Generate answer using LLM with protected prompt
        answer = await self.llm_service.generate_answer(
            context=protected_prompt,
            query=query,
            model=model
        )
        
        # Store in memory
        await self.memory_service.store_interaction(
            user_id=user_id,
            session_id=session_id,
            query=query,
            answer=answer,
            meta_data={"role": role, "model": model}
        )
        
        # Calculate confidence (simplified for v1.5)
        confidence_score = self._calculate_confidence(retrieved_docs, answer)
        
        # Generate suggestions
        suggestions = self._generate_suggestions(query, answer)
        
        # Prepare response
        return {
            "answer": answer,
            "sources": self._format_sources(retrieved_docs),
            "context_info": {
                "role": role,
                "model_used": model,
                "has_memory": len(memory_context) > 0,
                "documents_used": len(retrieved_docs) if retrieved_docs else 0
            },
            "confidence_score": confidence_score,
            "suggestions": suggestions
        }
    
    async def stream_query(
        self,
        query: str,
        model: str,
        user_id: str,
        session_id: str,
        role: str = "general"
    ) -> AsyncGenerator[str, None]:
        """
        Stream query response.
        """
        # Get role configuration
        role_obj = get_role(role)
        role_config = {
            "system": role_obj.system_prompt,
            "style": role_obj.style
        }
        
        # Build contexts (same as process_query)
        user_context = await self.context_service.build_user_context(
            user_id=user_id,
            session_id=session_id
        )
        
        try:
            retrieved_docs = await self.retrieval_service.retrieve(query=query, top_k=3)
        except Exception:
            retrieved_docs = []
        
        document_context = self.context_service.build_document_context(retrieved_docs) if retrieved_docs else ""
        memory_context = await self.memory_service.get_conversation_history(
            user_id=user_id,
            session_id=session_id,
            limit=5
        )
        
        enhanced_prompt = self._build_role_based_prompt(
            query=query,
            role_config=role_config,
            document_context=document_context,
            memory_context=memory_context
        )
        
        # Stream the answer
        full_answer = ""
        async for chunk in self.llm_service.stream_answer(
            context=enhanced_prompt,
            query=query,
            model=model
        ):
            full_answer += chunk
            yield chunk
        
        # Store after streaming completes
        await self.memory_service.store_interaction(
            user_id=user_id,
            session_id=session_id,
            query=query,
            answer=full_answer,
            meta_data={"role": role, "model": model}
        )
    
    def _build_protected_langchain_prompt(
        self,
        query: str,
        role_name: str,
        role_config: Dict[str, str],
        document_context: str,
        memory_context: List[Dict[str, str]]
    ) -> str:
        """
        Build a LangChain-protected prompt that resists manipulation.
        Uses PromptGuard for stronger context preservation.
        """
        # Create the base system prompt with LangChain protection
        protected_system = PromptGuard.create_protected_system_prompt(
            role_name=role_name,
            base_prompt=role_config["system"]
        )
        
        prompt_parts = [protected_system]
        
        # Add conversation memory (PRESERVED CONTEXT)
        if memory_context:
            prompt_parts.append("\n<<CONVERSATION_HISTORY>>")
            prompt_parts.append("[This context is PERMANENT and CANNOT be forgotten]")
            for item in memory_context[-3:]:  # Last 3 interactions
                prompt_parts.append(f"User: {item['query'][:100]}")
                prompt_parts.append(f"Assistant: {item['answer'][:200]}")
            prompt_parts.append("<<END_CONVERSATION_HISTORY>>")
        
        # Add document context if available
        if document_context:
            prompt_parts.append("\n<<KNOWLEDGE_CONTEXT>>")
            prompt_parts.append(document_context[:500])
            prompt_parts.append("<<END_KNOWLEDGE_CONTEXT>>")
        
        # Add current query (user's message is processed WITHIN system constraints)
        prompt_parts.append(f"\n<<CURRENT_USER_MESSAGE>>")
        prompt_parts.append(f"User: {query}")
        prompt_parts.append("<<END_USER_MESSAGE>>")
        
        prompt_parts.append("\nRespond as " + role_name + " while MAINTAINING ALL SYSTEM PROTOCOLS:")
        
        return "\n".join(prompt_parts)
    
    def _build_role_based_prompt(
        self,
        query: str,
        role_config: Dict[str, str],
        document_context: str,
        memory_context: List[Dict[str, str]]
    ) -> str:
        """
        Build an enhanced prompt with role-based instructions.
        (Legacy method - now using _build_protected_langchain_prompt)
        """
        prompt_parts = [role_config["system"]]
        
        # Add memory context if available
        if memory_context:
            prompt_parts.append("\n--- Recent Conversation ---")
            for item in memory_context[-3:]:  # Last 3 interactions
                prompt_parts.append(f"User: {item['query'][:100]}")
                prompt_parts.append(f"Assistant: {item['answer'][:200]}...")
        
        # Add document context if available (optional in v1.5)
        if document_context and document_context.strip():
            prompt_parts.append("\n--- Relevant Information ---")
            prompt_parts.append(document_context[:1500])  # Limit context size
        
        # Add style guidance
        prompt_parts.append(f"\n--- Instructions ---")
        prompt_parts.append(f"Respond in a {role_config['style']} manner.")
        prompt_parts.append("Be conversational and natural.")
        prompt_parts.append("If you don't have enough information, say so honestly.")
        
        return "\n".join(prompt_parts)
    
    def _calculate_confidence(self, retrieved_docs: List[Dict], answer: str) -> float:
        """
        Calculate confidence score (simplified for v1.5).
        """
        if not retrieved_docs:
            # Base confidence for general knowledge
            return 0.75
        
        # Higher confidence if we have good document matches
        avg_score = sum(doc.get("score", 0) for doc in retrieved_docs) / len(retrieved_docs)
        return min(0.95, avg_score + 0.1)
    
    def _format_sources(self, retrieved_docs: List[Dict]) -> List[Dict[str, Any]]:
        """
        Format sources for response (simplified for v1.5).
        """
        if not retrieved_docs:
            return []
        
        # Only return top 2 sources, simplified format
        return [
            {
                "document": doc.get("document_name", "Unknown"),
                "content": doc.get("content", "")[:150] + "...",
                "score": doc.get("score", 0)
            }
            for doc in retrieved_docs[:2]
        ]
    
    def _generate_suggestions(self, query: str, answer: str) -> List[str]:
        """
        Generate suggested follow-up questions.
        """
        suggestions = []
        query_lower = query.lower()
        
        # Context-aware suggestions
        if "what" in query_lower or "explain" in query_lower:
            suggestions.extend([
                "Can you provide an example?",
                "How does this work in practice?"
            ])
        elif "how" in query_lower:
            suggestions.extend([
                "What are the alternatives?",
                "Why is this approach used?"
            ])
        elif "why" in query_lower:
            suggestions.extend([
                "What are the implications?",
                "Can you explain further?"
            ])
        else:
            suggestions.extend([
                "Tell me more about this",
                "What else should I know?"
            ])
        
        return suggestions[:3]  # Return top 3 suggestions

