"""
Context Assembler - Smart context window management with token budgeting.
Week 3: Advanced RAG
"""

from typing import List, Dict, Any
import logging

logger = logging.getLogger(__name__)


class ContextAssembler:
    """
    Assemble optimal context from multiple sources.
    
    Features:
    - Token budget management
    - Smart truncation
    - Relevance-based selection
    - Deduplication
    - Source attribution
    """
    
    def __init__(
        self,
        max_tokens: int = 4000,
        reserve_tokens: int = 500  # Reserve for prompt template
    ):
        """
        Initialize Context Assembler.
        
        Args:
            max_tokens: Maximum context tokens
            reserve_tokens: Tokens to reserve for prompt template
        """
        self.max_tokens = max_tokens
        self.reserve_tokens = reserve_tokens
        self.available_tokens = max_tokens - reserve_tokens
    
    def assemble(
        self,
        chunks: List[Dict[str, Any]],
        prioritize_by: str = "score"  # "score", "recency", "source"
    ) -> Dict[str, Any]:
        """
        Assemble context from chunks with token budget.
        
        Args:
            chunks: List of content chunks
            prioritize_by: How to prioritize chunks
            
        Returns:
            Assembled context dictionary
        """
        if not chunks:
            return {
                "context": "",
                "chunks_used": 0,
                "tokens_used": 0,
                "sources": []
            }
        
        try:
            # 1. Deduplicate
            unique_chunks = self._deduplicate(chunks)
            
            # 2. Sort by priority
            sorted_chunks = self._sort_chunks(unique_chunks, prioritize_by)
            
            # 3. Select within token budget
            selected = self._select_within_budget(sorted_chunks)
            
            # 4. Format context
            context_text = self._format_context(selected)
            
            # 5. Extract sources
            sources = self._extract_sources(selected)
            
            return {
                "context": context_text,
                "chunks_used": len(selected),
                "total_available": len(chunks),
                "tokens_used": self._count_tokens(context_text),
                "sources": sources
            }
            
        except Exception as e:
            logger.error(f"Context assembly failed: {e}")
            return {
                "context": "",
                "chunks_used": 0,
                "tokens_used": 0,
                "sources": [],
                "error": str(e)
            }
    
    def _deduplicate(self, chunks: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """
        Remove duplicate or highly similar chunks.
        
        Args:
            chunks: List of chunks
            
        Returns:
            Deduplicated chunks
        """
        unique = []
        seen_content = set()
        
        for chunk in chunks:
            content = chunk.get("content", "")
            
            # Use first 100 characters as fingerprint
            fingerprint = content[:100].lower().strip()
            
            if fingerprint and fingerprint not in seen_content:
                unique.append(chunk)
                seen_content.add(fingerprint)
        
        logger.info(f"Deduplicated: {len(chunks)} -> {len(unique)} chunks")
        
        return unique
    
    def _sort_chunks(
        self,
        chunks: List[Dict[str, Any]],
        prioritize_by: str
    ) -> List[Dict[str, Any]]:
        """
        Sort chunks by priority.
        
        Args:
            chunks: List of chunks
            prioritize_by: Sorting criterion
            
        Returns:
            Sorted chunks
        """
        if prioritize_by == "score":
            # Sort by relevance score (descending)
            return sorted(
                chunks,
                key=lambda x: x.get("score", 0) + x.get("rerank_score", 0),
                reverse=True
            )
        
        elif prioritize_by == "recency":
            # Sort by timestamp if available
            return sorted(
                chunks,
                key=lambda x: x.get("timestamp", 0),
                reverse=True
            )
        
        elif prioritize_by == "source":
            # Prioritize certain sources
            source_priority = {"vector": 3, "keyword": 2, "graph": 1, "web": 1}
            return sorted(
                chunks,
                key=lambda x: (
                    source_priority.get(x.get("source", ""), 0),
                    x.get("score", 0)
                ),
                reverse=True
            )
        
        else:
            return chunks
    
    def _select_within_budget(
        self,
        chunks: List[Dict[str, Any]]
    ) -> List[Dict[str, Any]]:
        """
        Select chunks that fit within token budget.
        
        Args:
            chunks: Sorted chunks
            
        Returns:
            Selected chunks
        """
        selected = []
        token_count = 0
        
        for chunk in chunks:
            content = chunk.get("content", "")
            chunk_tokens = self._count_tokens(content)
            
            if token_count + chunk_tokens <= self.available_tokens:
                selected.append(chunk)
                token_count += chunk_tokens
            else:
                # Try truncating last chunk
                if not selected:  # At least include first chunk (truncated)
                    truncated = self._truncate_to_budget(content, self.available_tokens)
                    chunk_copy = chunk.copy()
                    chunk_copy["content"] = truncated
                    chunk_copy["truncated"] = True
                    selected.append(chunk_copy)
                break
        
        logger.info(f"Selected {len(selected)}/{len(chunks)} chunks ({token_count} tokens)")
        
        return selected
    
    def _format_context(self, chunks: List[Dict[str, Any]]) -> str:
        """
        Format chunks into context string.
        
        Args:
            chunks: Selected chunks
            
        Returns:
            Formatted context
        """
        if not chunks:
            return ""
        
        formatted_parts = []
        
        for i, chunk in enumerate(chunks, 1):
            content = chunk.get("content", "")
            source = chunk.get("source", "unknown")
            score = chunk.get("rerank_score") or chunk.get("score", 0.0)
            
            # Format with source attribution
            formatted = f"[Source {i} ({source}, relevance: {score:.2f})]:\n{content}\n"
            formatted_parts.append(formatted)
        
        return "\n".join(formatted_parts)
    
    def _extract_sources(self, chunks: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """
        Extract source information for citations.
        
        Args:
            chunks: Selected chunks
            
        Returns:
            List of source dictionaries
        """
        sources = []
        
        for i, chunk in enumerate(chunks, 1):
            sources.append({
                "id": i,
                "source_type": chunk.get("source", "unknown"),
                "score": chunk.get("rerank_score") or chunk.get("score", 0.0),
                "metadata": chunk.get("metadata", {}),
                "truncated": chunk.get("truncated", False)
            })
        
        return sources
    
    def _count_tokens(self, text: str) -> int:
        """
        Estimate token count (simple word-based).
        
        Args:
            text: Text to count
            
        Returns:
            Estimated token count
        """
        # Simple approximation: ~1.3 tokens per word
        words = len(text.split())
        return int(words * 1.3)
    
    def _truncate_to_budget(self, text: str, max_tokens: int) -> str:
        """
        Truncate text to fit token budget.
        
        Args:
            text: Text to truncate
            max_tokens: Maximum tokens
            
        Returns:
            Truncated text
        """
        words = text.split()
        max_words = int(max_tokens / 1.3)  # Reverse token calculation
        
        if len(words) <= max_words:
            return text
        
        truncated_words = words[:max_words]
        return " ".join(truncated_words) + "..."
    
    def assemble_multi_source(
        self,
        vector_chunks: List[Dict[str, Any]],
        keyword_chunks: List[Dict[str, Any]],
        graph_chunks: List[Dict[str, Any]]
    ) -> Dict[str, Any]:
        """
        Assemble context from multiple source types.
        
        Args:
            vector_chunks: Vector search results
            keyword_chunks: Keyword search results
            graph_chunks: Graph search results
            
        Returns:
            Assembled context
        """
        # Combine all chunks
        all_chunks = vector_chunks + keyword_chunks + graph_chunks
        
        # Use standard assembly
        return self.assemble(all_chunks, prioritize_by="score")

