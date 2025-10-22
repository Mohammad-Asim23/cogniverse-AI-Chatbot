"""
Hybrid Search Engine - Combines Vector, Keyword (BM25), and Graph search.
Week 3: Advanced RAG
"""

from typing import List, Dict, Any, Optional
from services.retrieval_service import RetrievalService
from services.graph_service import Neo4jGraphService
from rank_bm25 import BM25Okapi
import logging

logger = logging.getLogger(__name__)


class HybridSearchEngine:
    """
    Combines multiple search strategies for optimal retrieval.
    
    Search Methods:
    - Vector search (semantic similarity)
    - BM25 keyword search (lexical matching)
    - Graph search (relationship-based)
    
    Fusion Strategy:
    - Reciprocal Rank Fusion (RRF)
    - Weighted combination
    """
    
    def __init__(
        self,
        retrieval_service: RetrievalService,
        graph_service: Optional[Neo4jGraphService] = None,
        vector_weight: float = 0.5,
        keyword_weight: float = 0.3,
        graph_weight: float = 0.2
    ):
        """
        Initialize Hybrid Search Engine.
        
        Args:
            retrieval_service: Vector retrieval service
            graph_service: Optional graph service
            vector_weight: Weight for vector search
            keyword_weight: Weight for keyword search
            graph_weight: Weight for graph search
        """
        self.retrieval_service = retrieval_service
        self.graph_service = graph_service
        self.vector_weight = vector_weight
        self.keyword_weight = keyword_weight
        self.graph_weight = graph_weight
        
        # BM25 corpus (will be populated dynamically)
        self.bm25_corpus = []
        self.bm25_index = None
        self.corpus_metadata = []
    
    async def search(
        self,
        query: str,
        top_k: int = 10,
        enable_vector: bool = True,
        enable_keyword: bool = True,
        enable_graph: bool = True
    ) -> List[Dict[str, Any]]:
        """
        Perform hybrid search.
        
        Args:
            query: Search query
            top_k: Number of results to return
            enable_vector: Enable vector search
            enable_keyword: Enable BM25 keyword search
            enable_graph: Enable graph search
            
        Returns:
            List of search results with scores
        """
        all_results = []
        
        try:
            # 1. Vector Search
            if enable_vector:
                vector_results = await self._vector_search(query, top_k)
                all_results.extend(vector_results)
                logger.info(f"Vector search: {len(vector_results)} results")
            
            # 2. Keyword Search (BM25)
            if enable_keyword:
                keyword_results = await self._keyword_search(query, top_k)
                all_results.extend(keyword_results)
                logger.info(f"Keyword search: {len(keyword_results)} results")
            
            # 3. Graph Search
            if enable_graph and self.graph_service:
                graph_results = await self._graph_search(query, top_k)
                all_results.extend(graph_results)
                logger.info(f"Graph search: {len(graph_results)} results")
            
            # 4. Fusion: Combine and re-rank
            fused_results = self._reciprocal_rank_fusion(all_results, top_k)
            
            logger.info(f"Hybrid search complete: {len(fused_results)} final results")
            
            return fused_results
            
        except Exception as e:
            logger.error(f"Hybrid search failed: {e}")
            return []
    
    async def _vector_search(self, query: str, top_k: int) -> List[Dict[str, Any]]:
        """
        Perform vector similarity search.
        
        Args:
            query: Search query
            top_k: Number of results
            
        Returns:
            List of results with 'vector' source
        """
        try:
            results = await self.retrieval_service.retrieve_similar_documents(
                query=query,
                top_k=top_k
            )
            
            formatted = []
            for i, result in enumerate(results):
                formatted.append({
                    "content": result.get("content", ""),
                    "score": result.get("similarity_score", 0.0),
                    "rank": i + 1,
                    "source": "vector",
                    "metadata": result.get("metadata", {})
                })
            
            return formatted
        except Exception as e:
            logger.error(f"Vector search failed: {e}")
            return []
    
    async def _keyword_search(self, query: str, top_k: int) -> List[Dict[str, Any]]:
        """
        Perform BM25 keyword search.
        
        Args:
            query: Search query
            top_k: Number of results
            
        Returns:
            List of results with 'keyword' source
        """
        try:
            # Initialize BM25 if not done
            if not self.bm25_index and self.bm25_corpus:
                tokenized_corpus = [doc.lower().split() for doc in self.bm25_corpus]
                self.bm25_index = BM25Okapi(tokenized_corpus)
            
            if not self.bm25_index:
                logger.warning("BM25 index not initialized, building from retrieval service")
                await self._build_bm25_index()
            
            # Search
            query_tokens = query.lower().split()
            scores = self.bm25_index.get_scores(query_tokens)
            
            # Get top-k
            top_indices = sorted(range(len(scores)), key=lambda i: scores[i], reverse=True)[:top_k]
            
            results = []
            for rank, idx in enumerate(top_indices):
                if idx < len(self.bm25_corpus):
                    results.append({
                        "content": self.bm25_corpus[idx],
                        "score": float(scores[idx]),
                        "rank": rank + 1,
                        "source": "keyword",
                        "metadata": self.corpus_metadata[idx] if idx < len(self.corpus_metadata) else {}
                    })
            
            return results
            
        except Exception as e:
            logger.error(f"Keyword search failed: {e}")
            return []
    
    async def _graph_search(self, query: str, top_k: int) -> List[Dict[str, Any]]:
        """
        Perform graph-based search.
        
        Args:
            query: Search query
            top_k: Number of results
            
        Returns:
            List of results with 'graph' source
        """
        if not self.graph_service or not self.graph_service.is_connected():
            return []
        
        try:
            # Extract entities from query
            entities = self._extract_entities(query)
            
            results = []
            for entity in entities[:top_k]:
                related = await self.graph_service.find_related_concepts(entity, limit=3)
                
                if related:
                    content = f"Entity: {entity}\nRelated concepts: {', '.join([r.get('name', '') for r in related])}"
                    results.append({
                        "content": content,
                        "score": 0.7,  # Fixed score for graph results
                        "rank": len(results) + 1,
                        "source": "graph",
                        "metadata": {"entity": entity, "related": related}
                    })
            
            return results
            
        except Exception as e:
            logger.error(f"Graph search failed: {e}")
            return []
    
    def _reciprocal_rank_fusion(
        self,
        results: List[Dict[str, Any]],
        top_k: int,
        k: int = 60
    ) -> List[Dict[str, Any]]:
        """
        Combine results using Reciprocal Rank Fusion (RRF).
        
        RRF formula: score = sum(1 / (k + rank)) for each result
        
        Args:
            results: All results from different sources
            top_k: Number of final results
            k: RRF constant (default: 60)
            
        Returns:
            Fused and re-ranked results
        """
        # Group by content (deduplicate)
        content_map = {}
        
        for result in results:
            content = result.get("content", "")[:100]  # Use first 100 chars as key
            
            if content not in content_map:
                content_map[content] = {
                    "content": result.get("content", ""),
                    "sources": [],
                    "rrf_score": 0.0,
                    "metadata": result.get("metadata", {})
                }
            
            # Calculate RRF score
            rank = result.get("rank", 1)
            source = result.get("source", "unknown")
            original_score = result.get("score", 0.0)
            
            rrf_contribution = 1.0 / (k + rank)
            
            # Apply source weights
            if source == "vector":
                rrf_contribution *= self.vector_weight
            elif source == "keyword":
                rrf_contribution *= self.keyword_weight
            elif source == "graph":
                rrf_contribution *= self.graph_weight
            
            content_map[content]["rrf_score"] += rrf_contribution
            content_map[content]["sources"].append({
                "source": source,
                "rank": rank,
                "score": original_score
            })
        
        # Sort by RRF score
        fused = sorted(
            content_map.values(),
            key=lambda x: x["rrf_score"],
            reverse=True
        )
        
        return fused[:top_k]
    
    async def _build_bm25_index(self):
        """Build BM25 index from existing corpus."""
        # This would ideally load from the vector DB
        # For now, using placeholder
        logger.warning("BM25 index building from retrieval service (limited)")
        
        # Get some documents to build index
        sample_query = "general knowledge"
        results = await self.retrieval_service.retrieve_similar_documents(
            query=sample_query,
            top_k=100
        )
        
        self.bm25_corpus = [r.get("content", "") for r in results]
        self.corpus_metadata = [r.get("metadata", {}) for r in results]
        
        if self.bm25_corpus:
            tokenized_corpus = [doc.lower().split() for doc in self.bm25_corpus]
            self.bm25_index = BM25Okapi(tokenized_corpus)
            logger.info(f"BM25 index built with {len(self.bm25_corpus)} documents")
    
    def _extract_entities(self, text: str) -> List[str]:
        """Extract entities from text (simplified)."""
        words = text.split()
        entities = [w.strip(",.!?") for w in words if len(w) > 3 and w[0].isupper()]
        return entities if entities else [text]
    
    def set_corpus(self, corpus: List[str], metadata: List[Dict[str, Any]] = None):
        """
        Set corpus for BM25 search.
        
        Args:
            corpus: List of documents
            metadata: Optional metadata for each document
        """
        self.bm25_corpus = corpus
        self.corpus_metadata = metadata or [{} for _ in corpus]
        
        # Build BM25 index
        tokenized_corpus = [doc.lower().split() for doc in corpus]
        self.bm25_index = BM25Okapi(tokenized_corpus)
        
        logger.info(f"BM25 corpus updated: {len(corpus)} documents")

