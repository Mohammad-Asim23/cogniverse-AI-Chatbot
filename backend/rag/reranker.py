"""
Cross-Encoder Re-ranker for improving retrieval relevance.
Week 3: Advanced RAG
"""

from typing import List, Dict, Any
import logging

logger = logging.getLogger(__name__)

# Try to import sentence-transformers, fall back to simple scoring
try:
    from sentence_transformers import CrossEncoder
    CROSSENCODER_AVAILABLE = True
except ImportError:
    CROSSENCODER_AVAILABLE = False
    logger.warning("sentence-transformers not available, using fallback re-ranking")


class CrossEncoderReranker:
    """
    Re-rank retrieved documents using cross-encoder models.
    
    Cross-encoders provide more accurate relevance scores than bi-encoders
    by encoding query and document together.
    
    Default model: 'cross-encoder/ms-marco-MiniLM-L-6-v2'
    """
    
    def __init__(self, model_name: str = "cross-encoder/ms-marco-MiniLM-L-6-v2"):
        """
        Initialize Cross-Encoder Re-ranker.
        
        Args:
            model_name: HuggingFace model name
        """
        self.model_name = model_name
        self.model = None
        
        if CROSSENCODER_AVAILABLE:
            try:
                self.model = CrossEncoder(model_name)
                logger.info(f"Loaded cross-encoder model: {model_name}")
            except Exception as e:
                logger.error(f"Failed to load cross-encoder: {e}")
                self.model = None
        else:
            logger.warning("Cross-encoder not available, using fallback")
    
    def rerank(
        self,
        query: str,
        documents: List[Dict[str, Any]],
        top_k: int = 5,
        score_threshold: float = 0.0
    ) -> List[Dict[str, Any]]:
        """
        Re-rank documents based on query relevance.
        
        Args:
            query: Search query
            documents: List of documents to re-rank
            top_k: Number of results to return
            score_threshold: Minimum score threshold
            
        Returns:
            Re-ranked list of documents
        """
        if not documents:
            return []
        
        try:
            if self.model:
                return self._rerank_with_model(query, documents, top_k, score_threshold)
            else:
                return self._rerank_fallback(query, documents, top_k, score_threshold)
        except Exception as e:
            logger.error(f"Re-ranking failed: {e}, using fallback")
            return self._rerank_fallback(query, documents, top_k, score_threshold)
    
    def _rerank_with_model(
        self,
        query: str,
        documents: List[Dict[str, Any]],
        top_k: int,
        score_threshold: float
    ) -> List[Dict[str, Any]]:
        """Re-rank using cross-encoder model."""
        # Prepare query-document pairs
        pairs = [(query, doc.get("content", "")) for doc in documents]
        
        # Get scores
        scores = self.model.predict(pairs)
        
        # Add scores to documents
        reranked = []
        for doc, score in zip(documents, scores):
            doc_copy = doc.copy()
            doc_copy["rerank_score"] = float(score)
            doc_copy["original_score"] = doc.get("score", 0.0)
            
            if score >= score_threshold:
                reranked.append(doc_copy)
        
        # Sort by rerank score
        reranked.sort(key=lambda x: x["rerank_score"], reverse=True)
        
        logger.info(f"Re-ranked {len(documents)} -> {len(reranked)} documents (threshold: {score_threshold})")
        
        return reranked[:top_k]
    
    def _rerank_fallback(
        self,
        query: str,
        documents: List[Dict[str, Any]],
        top_k: int,
        score_threshold: float
    ) -> List[Dict[str, Any]]:
        """
        Fallback re-ranking using simple heuristics.
        
        Uses:
        - Keyword overlap
        - Length penalty
        - Original score boost
        """
        query_words = set(query.lower().split())
        
        reranked = []
        for doc in documents:
            content = doc.get("content", "").lower()
            content_words = set(content.split())
            
            # Keyword overlap score
            overlap = len(query_words.intersection(content_words))
            overlap_score = overlap / max(len(query_words), 1)
            
            # Length penalty (prefer medium-length docs)
            length = len(content.split())
            length_score = 1.0 if 50 <= length <= 300 else 0.8
            
            # Original score boost
            original_score = doc.get("score", 0.0)
            
            # Combined score
            combined_score = (overlap_score * 0.4 + original_score * 0.4 + length_score * 0.2)
            
            doc_copy = doc.copy()
            doc_copy["rerank_score"] = combined_score
            doc_copy["original_score"] = original_score
            
            if combined_score >= score_threshold:
                reranked.append(doc_copy)
        
        reranked.sort(key=lambda x: x["rerank_score"], reverse=True)
        
        return reranked[:top_k]
    
    def batch_rerank(
        self,
        queries: List[str],
        documents_list: List[List[Dict[str, Any]]],
        top_k: int = 5
    ) -> List[List[Dict[str, Any]]]:
        """
        Re-rank multiple query-document sets in batch.
        
        Args:
            queries: List of queries
            documents_list: List of document lists
            top_k: Number of results per query
            
        Returns:
            List of re-ranked document lists
        """
        results = []
        for query, documents in zip(queries, documents_list):
            reranked = self.rerank(query, documents, top_k)
            results.append(reranked)
        
        return results

