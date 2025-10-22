"""
Reasoner Agent - Answer synthesis and reasoning.
Week 2: Multi-Agent System
"""

from typing import Dict, Any, List
from agents.base_agent import BaseAgent, AgentRole, AgentResult
from services.llm_service import LLMService
import logging

logger = logging.getLogger(__name__)


class ReasonerAgent(BaseAgent):
    """
    Synthesizes information and generates reasoned responses.
    
    Responsibilities:
    - Analyze retrieved information
    - Synthesize coherent answers
    - Apply logical reasoning
    - Handle multi-step reasoning
    - Cite sources appropriately
    """
    
    def __init__(self, llm_service: LLMService):
        """
        Initialize Reasoner Agent.
        
        Args:
            llm_service: LLM service for generation
        """
        super().__init__(name="ReasonerAgent", role=AgentRole.REASONER)
        self.llm_service = llm_service
    
    def get_capabilities(self) -> List[str]:
        """Get agent capabilities."""
        return [
            "Multi-source synthesis",
            "Logical reasoning",
            "Source attribution",
            "Coherent answer generation",
            "Claim verification",
            "Inference making"
        ]
    
    async def process(self, input_data: Dict[str, Any]) -> AgentResult:
        """
        Process reasoning request.
        
        Args:
            input_data: Dict with 'query', 'context', 'retrieved_info', 'model'
            
        Returns:
            AgentResult with reasoned answer
        """
        query = input_data.get("query", "")
        context = input_data.get("context", {})
        retrieved_info = input_data.get("retrieved_info", [])
        model = input_data.get("model", "gemini-2.5-flash")
        
        if not query:
            return self._create_error_result("No query provided")
        
        try:
            # Build reasoning prompt
            reasoning_prompt = self._build_reasoning_prompt(
                query, context, retrieved_info
            )
            
            # Generate reasoned response
            response = await self.llm_service.generate_content(
                query=reasoning_prompt,
                model=model
            )
            
            # Extract sources
            sources = self._extract_sources(retrieved_info)
            
            # Calculate confidence
            confidence = self._calculate_reasoning_confidence(
                response, retrieved_info
            )
            
            return self._create_success_result(
                data={
                    "answer": response,
                    "sources": sources,
                    "reasoning_steps": self._extract_reasoning_steps(response),
                    "query": query
                },
                confidence=confidence,
                metadata={
                    "model": model,
                    "context_length": len(reasoning_prompt),
                    "sources_used": len(sources)
                }
            )
            
        except Exception as e:
            logger.error(f"Reasoning failed: {e}")
            return self._create_error_result(f"Reasoning failed: {str(e)}")
    
    def _build_reasoning_prompt(
        self,
        query: str,
        context: Dict[str, Any],
        retrieved_info: List[Dict[str, Any]]
    ) -> str:
        """
        Build comprehensive reasoning prompt.
        
        Args:
            query: User query
            context: Additional context
            retrieved_info: Retrieved information chunks
            
        Returns:
            Reasoning prompt string
        """
        # Format retrieved information
        context_parts = []
        for i, info in enumerate(retrieved_info, 1):
            content = info.get("content", "")
            source = info.get("source", "unknown")
            score = info.get("score", 0.0)
            
            context_parts.append(
                f"[Source {i} ({source}, relevance: {score:.2f})]:\n{content}\n"
            )
        
        context_text = "\n".join(context_parts) if context_parts else "No context available."
        
        # Build prompt
        prompt = f"""
You are an expert reasoning agent. Your task is to synthesize information from multiple sources and provide a comprehensive, well-reasoned answer to the user's question.

User Question: {query}

Retrieved Information:
{context_text}

Additional Context: {context}

Instructions:
1. Analyze the retrieved information carefully
2. Synthesize a coherent answer based on the evidence
3. Apply logical reasoning to connect ideas
4. If information is conflicting, acknowledge it and explain
5. If information is insufficient, state what's missing
6. Cite sources when making claims (use [Source X] notation)
7. Be precise and factual

Provide a well-structured, comprehensive answer:
        """
        
        return prompt.strip()
    
    def _extract_sources(self, retrieved_info: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """
        Extract source information for citation.
        
        Args:
            retrieved_info: Retrieved information
            
        Returns:
            List of source dictionaries
        """
        sources = []
        for i, info in enumerate(retrieved_info, 1):
            sources.append({
                "id": i,
                "source_type": info.get("source", "unknown"),
                "score": info.get("score", 0.0),
                "metadata": info.get("metadata", {})
            })
        return sources
    
    def _extract_reasoning_steps(self, response: str) -> List[str]:
        """
        Extract reasoning steps from response (if present).
        
        Args:
            response: LLM response
            
        Returns:
            List of reasoning steps
        """
        # Simple extraction: look for numbered lists or step markers
        steps = []
        lines = response.split("\n")
        
        for line in lines:
            line = line.strip()
            if line and (
                line[0].isdigit() or 
                line.startswith("-") or 
                line.startswith("*") or
                "first," in line.lower() or
                "second," in line.lower() or
                "therefore," in line.lower()
            ):
                steps.append(line)
        
        return steps if steps else ["Generated comprehensive answer"]
    
    def _calculate_reasoning_confidence(
        self,
        response: str,
        retrieved_info: List[Dict[str, Any]]
    ) -> float:
        """
        Calculate confidence in reasoning.
        
        Args:
            response: Generated response
            retrieved_info: Retrieved information
            
        Returns:
            Confidence score (0.0-1.0)
        """
        confidence = 0.5  # Base confidence
        
        # Boost for longer, detailed responses
        if len(response) > 200:
            confidence += 0.1
        if len(response) > 500:
            confidence += 0.1
        
        # Boost for using multiple sources
        if len(retrieved_info) >= 3:
            confidence += 0.1
        if len(retrieved_info) >= 5:
            confidence += 0.1
        
        # Boost for high-quality retrieved info
        avg_score = sum(r.get("score", 0.0) for r in retrieved_info) / max(len(retrieved_info), 1)
        confidence += avg_score * 0.2
        
        # Penalty for uncertainty markers
        uncertainty_markers = ["maybe", "possibly", "might", "unclear", "unsure", "don't know"]
        response_lower = response.lower()
        uncertainty_count = sum(1 for marker in uncertainty_markers if marker in response_lower)
        confidence -= min(uncertainty_count * 0.05, 0.2)
        
        return max(0.0, min(confidence, 1.0))
    
    async def chain_of_thought_reasoning(
        self,
        query: str,
        context: Dict[str, Any],
        model: str = "gemini-2.5-pro"
    ) -> Dict[str, Any]:
        """
        Perform chain-of-thought reasoning for complex queries.
        
        Args:
            query: Complex query
            context: Context information
            model: LLM model to use
            
        Returns:
            Reasoning chain and final answer
        """
        cot_prompt = f"""
Let's approach this step-by-step:

Question: {query}

Please reason through this carefully:
1. What is being asked?
2. What information do we have?
3. What can we infer?
4. What is the logical conclusion?

Provide your reasoning chain:
        """
        
        try:
            response = await self.llm_service.generate_content(
                query=cot_prompt,
                model=model
            )
            
            return {
                "reasoning_chain": response,
                "method": "chain_of_thought"
            }
        except Exception as e:
            logger.error(f"Chain-of-thought reasoning failed: {e}")
            return {
                "reasoning_chain": "Unable to perform chain-of-thought reasoning",
                "error": str(e)
            }

