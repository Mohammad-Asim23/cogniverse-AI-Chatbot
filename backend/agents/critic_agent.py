"""
Critic Agent - Response quality evaluation and validation.
Week 2: Multi-Agent System
"""

from typing import Dict, Any, List
from agents.base_agent import BaseAgent, AgentRole, AgentResult
from services.llm_service import LLMService
import logging
import re

logger = logging.getLogger(__name__)


class CriticAgent(BaseAgent):
    """
    Evaluates and critiques generated responses for quality.
    
    Responsibilities:
    - Assess answer quality
    - Verify factual accuracy
    - Check source attribution
    - Identify logical fallacies
    - Suggest improvements
    - Validate completeness
    """
    
    def __init__(self, llm_service: LLMService):
        """
        Initialize Critic Agent.
        
        Args:
            llm_service: LLM service for evaluation
        """
        super().__init__(name="CriticAgent", role=AgentRole.CRITIC)
        self.llm_service = llm_service
    
    def get_capabilities(self) -> List[str]:
        """Get agent capabilities."""
        return [
            "Quality assessment",
            "Factual verification",
            "Completeness checking",
            "Bias detection",
            "Source validation",
            "Improvement suggestions"
        ]
    
    async def process(self, input_data: Dict[str, Any]) -> AgentResult:
        """
        Process critique request.
        
        Args:
            input_data: Dict with 'query', 'answer', 'sources', 'context'
            
        Returns:
            AgentResult with critique and quality score
        """
        query = input_data.get("query", "")
        answer = input_data.get("answer", "")
        sources = input_data.get("sources", [])
        context = input_data.get("context", {})
        
        if not answer:
            return self._create_error_result("No answer provided to critique")
        
        try:
            # Perform multiple quality checks
            quality_score = 0.0
            critiques = []
            
            # 1. Relevance check
            relevance_score, relevance_critique = self._check_relevance(query, answer)
            quality_score += relevance_score * 0.3
            critiques.append(relevance_critique)
            
            # 2. Completeness check
            completeness_score, completeness_critique = self._check_completeness(query, answer)
            quality_score += completeness_score * 0.2
            critiques.append(completeness_critique)
            
            # 3. Factuality check
            factuality_score, factuality_critique = self._check_factuality(answer, sources)
            quality_score += factuality_score * 0.25
            critiques.append(factuality_critique)
            
            # 4. Clarity check
            clarity_score, clarity_critique = self._check_clarity(answer)
            quality_score += clarity_score * 0.15
            critiques.append(clarity_critique)
            
            # 5. Source attribution check
            attribution_score, attribution_critique = self._check_attribution(answer, sources)
            quality_score += attribution_score * 0.1
            critiques.append(attribution_critique)
            
            # Generate overall assessment
            overall_assessment = self._generate_assessment(quality_score, critiques)
            
            # Generate improvement suggestions
            suggestions = self._generate_suggestions(critiques, quality_score)
            
            return self._create_success_result(
                data={
                    "quality_score": round(quality_score, 2),
                    "assessment": overall_assessment,
                    "critiques": critiques,
                    "suggestions": suggestions,
                    "approved": quality_score >= 0.7
                },
                confidence=quality_score,
                metadata={
                    "relevance": round(relevance_score, 2),
                    "completeness": round(completeness_score, 2),
                    "factuality": round(factuality_score, 2),
                    "clarity": round(clarity_score, 2),
                    "attribution": round(attribution_score, 2)
                }
            )
            
        except Exception as e:
            logger.error(f"Critique failed: {e}")
            return self._create_error_result(f"Critique failed: {str(e)}")
    
    def _check_relevance(self, query: str, answer: str) -> tuple[float, Dict[str, Any]]:
        """
        Check if answer is relevant to query.
        
        Args:
            query: Original query
            answer: Generated answer
            
        Returns:
            Tuple of (score, critique_dict)
        """
        # Simple relevance check: keyword overlap
        query_words = set(query.lower().split())
        answer_words = set(answer.lower().split())
        
        common_words = query_words.intersection(answer_words)
        relevance_ratio = len(common_words) / max(len(query_words), 1)
        
        score = min(relevance_ratio * 2, 1.0)  # Scale up
        
        critique = {
            "aspect": "Relevance",
            "score": score,
            "feedback": (
                "Answer directly addresses the query" if score > 0.7 else
                "Answer somewhat relevant to query" if score > 0.4 else
                "Answer may not fully address the query"
            ),
            "passed": score > 0.5
        }
        
        return score, critique
    
    def _check_completeness(self, query: str, answer: str) -> tuple[float, Dict[str, Any]]:
        """
        Check if answer is complete.
        
        Args:
            query: Original query
            answer: Generated answer
            
        Returns:
            Tuple of (score, critique_dict)
        """
        # Length-based completeness (simple heuristic)
        answer_length = len(answer)
        
        if answer_length < 50:
            score = 0.3
            feedback = "Answer is too brief, lacks detail"
        elif answer_length < 150:
            score = 0.6
            feedback = "Answer provides some detail but could be more comprehensive"
        elif answer_length < 300:
            score = 0.8
            feedback = "Answer is adequately detailed"
        else:
            score = 0.9
            feedback = "Answer is comprehensive and detailed"
        
        critique = {
            "aspect": "Completeness",
            "score": score,
            "feedback": feedback,
            "passed": score > 0.6,
            "answer_length": answer_length
        }
        
        return score, critique
    
    def _check_factuality(
        self, 
        answer: str, 
        sources: List[Dict[str, Any]]
    ) -> tuple[float, Dict[str, Any]]:
        """
        Check factual accuracy (based on source quality).
        
        Args:
            answer: Generated answer
            sources: Sources used
            
        Returns:
            Tuple of (score, critique_dict)
        """
        if not sources:
            score = 0.5
            feedback = "No sources provided to verify factuality"
        else:
            # Average source scores
            source_scores = [s.get("score", 0.0) for s in sources]
            score = sum(source_scores) / len(source_scores) if source_scores else 0.5
            
            feedback = (
                "Backed by high-quality sources" if score > 0.7 else
                "Supported by moderate-quality sources" if score > 0.5 else
                "Sources may not fully support claims"
            )
        
        critique = {
            "aspect": "Factuality",
            "score": score,
            "feedback": feedback,
            "passed": score > 0.5,
            "sources_count": len(sources)
        }
        
        return score, critique
    
    def _check_clarity(self, answer: str) -> tuple[float, Dict[str, Any]]:
        """
        Check answer clarity and readability.
        
        Args:
            answer: Generated answer
            
        Returns:
            Tuple of (score, critique_dict)
        """
        # Simple clarity metrics
        sentences = answer.split(". ")
        num_sentences = len(sentences)
        avg_sentence_length = len(answer) / max(num_sentences, 1)
        
        # Good clarity: 2-5 sentences, 15-30 words per sentence
        clarity_score = 0.7  # Base score
        
        if 2 <= num_sentences <= 8:
            clarity_score += 0.1
        if 15 <= avg_sentence_length <= 30:
            clarity_score += 0.1
        if not any(word in answer.lower() for word in ["uh", "um", "like", "sort of"]):
            clarity_score += 0.1
        
        score = min(clarity_score, 1.0)
        
        critique = {
            "aspect": "Clarity",
            "score": score,
            "feedback": (
                "Answer is clear and well-structured" if score > 0.8 else
                "Answer is reasonably clear" if score > 0.6 else
                "Answer could be clearer"
            ),
            "passed": score > 0.6,
            "sentences": num_sentences
        }
        
        return score, critique
    
    def _check_attribution(
        self, 
        answer: str, 
        sources: List[Dict[str, Any]]
    ) -> tuple[float, Dict[str, Any]]:
        """
        Check if sources are properly attributed.
        
        Args:
            answer: Generated answer
            sources: Available sources
            
        Returns:
            Tuple of (score, critique_dict)
        """
        if not sources:
            score = 1.0  # No sources needed
            feedback = "No source attribution needed"
        else:
            # Check for citation markers
            citation_patterns = [r'\[Source \d+\]', r'\[s\d+\]', r'\[\d+\]']
            has_citations = any(re.search(pattern, answer) for pattern in citation_patterns)
            
            score = 0.9 if has_citations else 0.5
            feedback = (
                "Sources are properly cited" if has_citations else
                "Sources could be better cited in the answer"
            )
        
        critique = {
            "aspect": "Attribution",
            "score": score,
            "feedback": feedback,
            "passed": score > 0.5
        }
        
        return score, critique
    
    def _generate_assessment(
        self, 
        quality_score: float, 
        critiques: List[Dict[str, Any]]
    ) -> str:
        """
        Generate overall assessment.
        
        Args:
            quality_score: Overall quality score
            critiques: List of critiques
            
        Returns:
            Assessment string
        """
        if quality_score >= 0.8:
            return "Excellent: High-quality response that meets all criteria."
        elif quality_score >= 0.7:
            return "Good: Solid response with minor room for improvement."
        elif quality_score >= 0.6:
            return "Acceptable: Response meets minimum quality standards."
        elif quality_score >= 0.5:
            return "Fair: Response needs improvement in several areas."
        else:
            return "Poor: Response requires significant revision."
    
    def _generate_suggestions(
        self, 
        critiques: List[Dict[str, Any]], 
        quality_score: float
    ) -> List[str]:
        """
        Generate improvement suggestions.
        
        Args:
            critiques: List of critiques
            quality_score: Overall quality score
            
        Returns:
            List of suggestions
        """
        suggestions = []
        
        for critique in critiques:
            if not critique.get("passed", True):
                aspect = critique.get("aspect", "Unknown")
                feedback = critique.get("feedback", "")
                suggestions.append(f"Improve {aspect}: {feedback}")
        
        if quality_score < 0.7:
            suggestions.append("Consider rewriting for higher quality")
        
        if not suggestions:
            suggestions.append("No major improvements needed")
        
        return suggestions

