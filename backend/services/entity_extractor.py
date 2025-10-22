"""
Entity Extractor for Cogniverse v2.0
Extracts entities and relationships from text for graph storage.
"""

from typing import List, Dict, Any, Tuple
import logging
import re
import json

logger = logging.getLogger(__name__)


class EntityExtractor:
    """
    Extract entities and relationships from text.
    Uses LLM for intelligent extraction.
    """
    
    def __init__(self, llm_service=None):
        self.llm_service = llm_service
    
    async def extract_entities(
        self,
        text: str,
        domain: Optional[str] = None
    ) -> Tuple[List[Dict[str, Any]], List[Dict[str, Any]]]:
        """
        Extract entities and relationships from text.
        Returns (entities, relationships).
        """
        # If LLM available, use it for extraction
        if self.llm_service:
            return await self._extract_with_llm(text, domain)
        else:
            # Fallback to simple keyword extraction
            return await self._extract_simple(text)
    
    async def _extract_with_llm(
        self,
        text: str,
        domain: Optional[str] = None
    ) -> Tuple[List[Dict], List[Dict]]:
        """
        Use LLM to extract entities and relationships.
        """
        try:
            domain_context = f" in the {domain} domain" if domain else ""
            
            prompt = f"""Extract entities and their relationships from the following text{domain_context}.

Return a JSON object with two arrays:
1. "entities": List of entities with fields: id, label (type), name, properties (dict)
2. "relationships": List of relationships with fields: from_id, to_id, type

Text: {text[:1000]}

Example format:
{{
  "entities": [
    {{"id": "e1", "label": "Person", "name": "John", "properties": {{}}}},
    {{"id": "e2", "label": "Company", "name": "Acme", "properties": {{}}}}
  ],
  "relationships": [
    {{"from_id": "e1", "to_id": "e2", "type": "WORKS_AT"}}
  ]
}}

Extract key entities and relationships. Be concise."""
            
            # Generate extraction using LLM
            response = await self.llm_service.generate_answer(
                context="You are an entity extraction assistant. Extract structured data.",
                query=prompt,
                model="gemini-2.5-flash"  # Use fast model
            )
            
            # Parse JSON response
            # Try to find JSON in response
            json_match = re.search(r'\{.*\}', response, re.DOTALL)
            if json_match:
                data = json.loads(json_match.group())
                entities = data.get("entities", [])
                relationships = data.get("relationships", [])
                return entities, relationships
            
            logger.warning("No valid JSON found in LLM response")
            return [], []
            
        except Exception as e:
            logger.error(f"LLM extraction failed: {str(e)}")
            return await self._extract_simple(text)
    
    async def _extract_simple(self, text: str) -> Tuple[List[Dict], List[Dict]]:
        """
        Simple keyword-based extraction (fallback).
        """
        entities = []
        
        # Extract capitalized words/phrases as entities
        words = text.split()
        for i, word in enumerate(words):
            # Simple capitalized word detection
            if word[0].isupper() and len(word) > 2:
                entities.append({
                    "id": f"entity_{i}",
                    "label": "Concept",
                    "name": word.strip('.,!?'),
                    "properties": {}
                })
        
        return entities[:10], []  # Limit to 10 entities, no relationships
    
    def extract_keywords(self, text: str, max_keywords: int = 10) -> List[str]:
        """
        Extract keywords from text for simple entity creation.
        """
        # Remove punctuation
        text = re.sub(r'[^\w\s]', '', text.lower())
        
        # Split into words
        words = text.split()
        
        # Remove common stop words
        stop_words = {'the', 'a', 'an', 'and', 'or', 'but', 'in', 'on', 'at', 'to', 'for',
                     'of', 'with', 'by', 'from', 'is', 'are', 'was', 'were', 'be', 'been'}
        
        keywords = [w for w in words if w not in stop_words and len(w) > 3]
        
        # Get unique keywords
        seen = set()
        unique_keywords = []
        for k in keywords:
            if k not in seen:
                seen.add(k)
                unique_keywords.append(k)
        
        return unique_keywords[:max_keywords]


def get_entity_extractor(llm_service=None) -> EntityExtractor:
    """Get entity extractor instance."""
    return EntityExtractor(llm_service)

