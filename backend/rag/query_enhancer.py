"""
Query Enhancement using LLM-based rewriting and expansion.
Week 3: Advanced RAG
"""

from typing import List, Dict, Any
from services.llm_service import LLMService
import logging
import json

logger = logging.getLogger(__name__)


class QueryEnhancer:
    """
    Enhance user queries for better retrieval.
    
    Enhancement Techniques:
    - Query rewriting (clarification)
    - Query expansion (synonyms)
    - Multi-query generation
    - Intent classification
    """
    
    def __init__(self, llm_service: LLMService):
        """
        Initialize Query Enhancer.
        
        Args:
            llm_service: LLM service for generation
        """
        self.llm_service = llm_service
    
    async def enhance_query(
        self,
        query: str,
        enhance_type: str = "rewrite"  # "rewrite", "expand", "multi", "all"
    ) -> Dict[str, Any]:
        """
        Enhance query using specified technique.
        
        Args:
            query: Original query
            enhance_type: Type of enhancement
            
        Returns:
            Enhanced query dictionary
        """
        result = {
            "original": query,
            "rewritten": None,
            "expanded": None,
            "multi_queries": None,
            "intent": None
        }
        
        try:
            if enhance_type in ["rewrite", "all"]:
                result["rewritten"] = await self._rewrite_query(query)
            
            if enhance_type in ["expand", "all"]:
                result["expanded"] = await self._expand_query(query)
            
            if enhance_type in ["multi", "all"]:
                result["multi_queries"] = await self._generate_multi_queries(query)
            
            if enhance_type == "all":
                result["intent"] = await self._classify_intent(query)
            
            return result
            
        except Exception as e:
            logger.error(f"Query enhancement failed: {e}")
            return result
    
    async def _rewrite_query(self, query: str) -> str:
        """
        Rewrite query to be clearer and more specific.
        
        Args:
            query: Original query
            
        Returns:
            Rewritten query
        """
        prompt = f"""
Rewrite the following query to be clearer, more specific, and better for information retrieval.
Keep it concise (1-2 sentences max).

Original query: {query}

Rewritten query:
        """
        
        try:
            rewritten = await self.llm_service.generate_content(
                query=prompt,
                model="gemini-2.5-flash"
            )
            
            return rewritten.strip()
            
        except Exception as e:
            logger.error(f"Query rewriting failed: {e}")
            return query  # Return original if fails
    
    async def _expand_query(self, query: str) -> List[str]:
        """
        Expand query with synonyms and related terms.
        
        Args:
            query: Original query
            
        Returns:
            List of expanded query variations
        """
        prompt = f"""
Expand this query by adding synonyms and related terms.
Generate 3 variations of the query that mean the same thing but use different words.

Original query: {query}

Return as JSON list: ["variation1", "variation2", "variation3"]
        """
        
        try:
            response = await self.llm_service.generate_content(
                query=prompt,
                model="gemini-2.5-flash"
            )
            
            # Parse JSON
            response_text = response.strip()
            if "```json" in response_text:
                response_text = response_text.split("```json")[1].split("```")[0]
            elif "```" in response_text:
                response_text = response_text.split("```")[1].split("```")[0]
            
            variations = json.loads(response_text)
            
            return [query] + variations  # Include original
            
        except Exception as e:
            logger.error(f"Query expansion failed: {e}")
            return [query]
    
    async def _generate_multi_queries(self, query: str, count: int = 3) -> List[str]:
        """
        Generate multiple related queries from different angles.
        
        Args:
            query: Original query
            count: Number of queries to generate
            
        Returns:
            List of related queries
        """
        prompt = f"""
Generate {count} related but different queries that would help answer the original question.
Each query should approach the topic from a different angle.

Original query: {query}

Return as JSON list: ["query1", "query2", "query3"]
        """
        
        try:
            response = await self.llm_service.generate_content(
                query=prompt,
                model="gemini-2.5-flash"
            )
            
            # Parse JSON
            response_text = response.strip()
            if "```json" in response_text:
                response_text = response_text.split("```json")[1].split("```")[0]
            elif "```" in response_text:
                response_text = response_text.split("```")[1].split("```")[0]
            
            queries = json.loads(response_text)
            
            return [query] + queries  # Include original
            
        except Exception as e:
            logger.error(f"Multi-query generation failed: {e}")
            return [query]
    
    async def _classify_intent(self, query: str) -> Dict[str, Any]:
        """
        Classify query intent.
        
        Args:
            query: User query
            
        Returns:
            Intent classification
        """
        prompt = f"""
Classify the intent of this query.

Query: {query}

Possible intents:
- factual: Seeking factual information
- analytical: Requires analysis or comparison
- procedural: How-to or step-by-step
- conversational: General conversation
- creative: Creative or open-ended

Return as JSON: {{"intent": "type", "confidence": 0.0-1.0}}
        """
        
        try:
            response = await self.llm_service.generate_content(
                query=prompt,
                model="gemini-2.5-flash"
            )
            
            # Parse JSON
            response_text = response.strip()
            if "```json" in response_text:
                response_text = response_text.split("```json")[1].split("```")[0]
            elif "```" in response_text:
                response_text = response_text.split("```")[1].split("```")[0]
            
            intent = json.loads(response_text)
            
            return intent
            
        except Exception as e:
            logger.error(f"Intent classification failed: {e}")
            return {"intent": "unknown", "confidence": 0.0}
    
    async def enhance_for_retrieval(self, query: str) -> str:
        """
        Quick enhancement specifically for retrieval.
        Returns best query for vector search.
        
        Args:
            query: Original query
            
        Returns:
            Enhanced query string
        """
        enhanced = await self.enhance_query(query, enhance_type="rewrite")
        return enhanced.get("rewritten") or query

