"""
Dialogue Agent - Conversation management and response formatting.
Week 2: Multi-Agent System
"""

from typing import Dict, Any, List, Optional
from agents.base_agent import BaseAgent, AgentRole, AgentResult
from services.llm_service import LLMService
from services.memory_service import MemoryService
import logging

logger = logging.getLogger(__name__)


class DialogueAgent(BaseAgent):
    """
    Manages conversation flow and response formatting.
    
    Responsibilities:
    - Format final responses
    - Maintain conversation context
    - Generate follow-up questions
    - Add personality/style
    - Handle clarifications
    - Manage tone and engagement
    """
    
    def __init__(
        self, 
        llm_service: LLMService,
        memory_service: Optional[MemoryService] = None
    ):
        """
        Initialize Dialogue Agent.
        
        Args:
            llm_service: LLM service for generation
            memory_service: Optional memory service for context
        """
        super().__init__(name="DialogueAgent", role=AgentRole.DIALOGUE)
        self.llm_service = llm_service
        self.memory_service = memory_service
    
    def get_capabilities(self) -> List[str]:
        """Get agent capabilities."""
        return [
            "Response formatting",
            "Conversation management",
            "Follow-up generation",
            "Tone adjustment",
            "Context maintenance",
            "Clarification handling"
        ]
    
    async def process(self, input_data: Dict[str, Any]) -> AgentResult:
        """
        Process dialogue management request.
        
        Args:
            input_data: Dict with 'query', 'answer', 'context', 'style', 'session_id'
            
        Returns:
            AgentResult with formatted dialogue response
        """
        query = input_data.get("query", "")
        answer = input_data.get("answer", "")
        context = input_data.get("context", {})
        style = input_data.get("style", "professional")
        session_id = input_data.get("session_id", "default")
        role = input_data.get("role", "general")
        
        if not answer:
            return self._create_error_result("No answer provided to format")
        
        try:
            # Format response with style
            formatted_response = await self._format_response(
                query, answer, style, role
            )
            
            # Generate follow-up questions
            follow_ups = await self._generate_follow_ups(
                query, formatted_response, context
            )
            
            # Get conversation history if available
            history_summary = None
            if self.memory_service:
                history_summary = await self._get_conversation_summary(session_id)
            
            return self._create_success_result(
                data={
                    "response": formatted_response,
                    "follow_up_questions": follow_ups,
                    "conversation_summary": history_summary,
                    "tone": style,
                    "role": role
                },
                confidence=0.9,
                metadata={
                    "response_length": len(formatted_response),
                    "follow_ups_count": len(follow_ups)
                }
            )
            
        except Exception as e:
            logger.error(f"Dialogue management failed: {e}")
            return self._create_error_result(f"Dialogue management failed: {str(e)}")
    
    async def _format_response(
        self, 
        query: str, 
        answer: str, 
        style: str,
        role: str
    ) -> str:
        """
        Format response with appropriate style and structure.
        
        Args:
            query: Original query
            answer: Raw answer
            style: Response style (professional, casual, concise, detailed)
            role: Agent role (affects tone)
            
        Returns:
            Formatted response string
        """
        # Simple formatting based on style
        if style == "concise":
            # Summarize if too long
            if len(answer) > 300:
                # TODO: Use LLM to summarize
                answer = answer[:300] + "..."
        
        elif style == "detailed":
            # Ensure comprehensive response
            if len(answer) < 200:
                # Add "Let me elaborate..." if too short
                answer += "\n\nLet me know if you'd like more details on any specific aspect."
        
        elif style == "casual":
            # Add conversational elements
            greetings = ["Great question!", "Happy to help!", "Here's what I found:"]
            closings = ["Hope this helps!", "Let me know if you have questions!", "Feel free to ask more!"]
            # Prepend/append randomly
            answer = f"{greetings[0]}\n\n{answer}\n\n{closings[0]}"
        
        # Role-specific adjustments
        if role == "tutor":
            # Add pedagogical elements
            if "?" not in answer:
                answer += "\n\nDo you understand this concept, or would you like me to explain it differently?"
        
        elif role == "research":
            # Add citations reminder
            if "[Source" not in answer:
                answer += "\n\n(Note: For full academic rigor, please refer to primary sources.)"
        
        return answer.strip()
    
    async def _generate_follow_ups(
        self, 
        query: str, 
        answer: str, 
        context: Dict[str, Any]
    ) -> List[str]:
        """
        Generate relevant follow-up questions.
        
        Args:
            query: Original query
            answer: Generated answer
            context: Additional context
            
        Returns:
            List of follow-up questions
        """
        # Simple follow-up generation (can be enhanced with LLM)
        follow_ups = []
        
        # Extract key topics from answer (simplified)
        words = answer.split()
        key_terms = [w.strip(",.!?") for w in words if len(w) > 6 and w[0].isupper()][:3]
        
        if key_terms:
            follow_ups.append(f"Would you like to know more about {key_terms[0].lower()}?")
        
        # Generic follow-ups
        follow_ups.extend([
            "Can you provide a specific example?",
            "How does this relate to your use case?"
        ])
        
        return follow_ups[:3]  # Return top 3
    
    async def _get_conversation_summary(self, session_id: str) -> Optional[str]:
        """
        Get summary of conversation history.
        
        Args:
            session_id: Chat session ID
            
        Returns:
            Conversation summary or None
        """
        if not self.memory_service:
            return None
        
        try:
            history = await self.memory_service.get_conversation_history(
                session_id=session_id,
                limit=5
            )
            
            if not history:
                return "This is the start of your conversation."
            
            # Simple summary
            return f"You've asked {len(history)} questions in this session."
            
        except Exception as e:
            logger.error(f"Failed to get conversation summary: {e}")
            return None
    
    async def handle_clarification(
        self, 
        original_query: str, 
        clarification_request: str
    ) -> str:
        """
        Handle requests for clarification.
        
        Args:
            original_query: Original user query
            clarification_request: What needs clarification
            
        Returns:
            Clarification response
        """
        prompt = f"""
The user originally asked: {original_query}

They now need clarification on: {clarification_request}

Provide a clear, concise clarification that helps them understand better.
        """
        
        try:
            response = await self.llm_service.generate_content(
                query=prompt,
                model="gemini-2.5-flash"
            )
            return response
        except Exception as e:
            logger.error(f"Clarification generation failed: {e}")
            return "I apologize, but I need more information to provide clarification. Could you rephrase your question?"
    
    def adjust_tone(self, response: str, target_tone: str) -> str:
        """
        Adjust response tone.
        
        Args:
            response: Original response
            target_tone: Target tone (formal, casual, empathetic, enthusiastic)
            
        Returns:
            Tone-adjusted response
        """
        # Simple tone adjustment (can be enhanced with LLM)
        if target_tone == "empathetic":
            response = "I understand this is important to you. " + response
        elif target_tone == "enthusiastic":
            response = response.replace(".", "!")
        elif target_tone == "formal":
            response = response.replace("can't", "cannot").replace("won't", "will not")
        
        return response
    
    async def generate_related_questions(
        self, 
        query: str, 
        answer: str,
        count: int = 3
    ) -> List[str]:
        """
        Generate related questions the user might ask.
        
        Args:
            query: Original query
            answer: Generated answer
            count: Number of questions to generate
            
        Returns:
            List of related questions
        """
        prompt = f"""
Based on this conversation:
Q: {query}
A: {answer[:200]}...

Generate {count} related questions the user might want to ask next.
Return only the questions, one per line.
        """
        
        try:
            response = await self.llm_service.generate_content(
                query=prompt,
                model="gemini-2.5-flash"
            )
            
            questions = [q.strip("- ") for q in response.split("\n") if q.strip()]
            return questions[:count]
            
        except Exception as e:
            logger.error(f"Related questions generation failed: {e}")
            return []
    
    def format_with_structure(self, answer: str) -> Dict[str, Any]:
        """
        Add structure to response (sections, bullet points, etc.).
        
        Args:
            answer: Raw answer
            
        Returns:
            Structured response dict
        """
        # Simple structure detection
        has_bullets = any(line.strip().startswith("-") or line.strip().startswith("*") 
                         for line in answer.split("\n"))
        has_numbers = any(line.strip()[0].isdigit() 
                         for line in answer.split("\n") if line.strip())
        
        return {
            "text": answer,
            "has_list": has_bullets or has_numbers,
            "is_structured": has_bullets or has_numbers,
            "sections": self._extract_sections(answer)
        }
    
    def _extract_sections(self, text: str) -> List[Dict[str, str]]:
        """Extract sections from text."""
        sections = []
        current_section = {"title": "Main", "content": ""}
        
        for line in text.split("\n"):
            if line.strip() and (line.strip().endswith(":") or line.isupper()):
                # Potential section header
                if current_section["content"]:
                    sections.append(current_section)
                current_section = {"title": line.strip(":"), "content": ""}
            else:
                current_section["content"] += line + "\n"
        
        if current_section["content"]:
            sections.append(current_section)
        
        return sections if len(sections) > 1 else []

