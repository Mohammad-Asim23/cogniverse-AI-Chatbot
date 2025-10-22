"""
Retriever Agent - Information fetching and context retrieval.
Week 2: Multi-Agent System
"""

from typing import Dict, Any, List, Optional
from agents.base_agent import BaseAgent, AgentRole, AgentResult
from services.retrieval_service import RetrievalService
from services.graph_service import Neo4jGraphService
from tools.tool_registry import ToolRegistry
import logging

logger = logging.getLogger(__name__)


class RetrieverAgent(BaseAgent):
    """
    Retrieves relevant information from multiple sources.
    
    Responsibilities:
    - Search vector database
    - Query knowledge graph
    - Call external tools (web search, APIs)
    - Aggregate retrieved information
    - Score relevance of retrieved chunks
    """
    
    def __init__(
        self,
        retrieval_service: RetrievalService,
        graph_service: Optional[Neo4jGraphService] = None,
        tool_registry: Optional[ToolRegistry] = None
    ):
        """
        Initialize Retriever Agent.
        
        Args:
            retrieval_service: Vector database retrieval service
            graph_service: Optional Neo4j graph service
            tool_registry: Optional tool registry for external searches
        """
        super().__init__(name="RetrieverAgent", role=AgentRole.RETRIEVER)
        self.retrieval_service = retrieval_service
        self.graph_service = graph_service
        self.tool_registry = tool_registry
    
    def get_capabilities(self) -> List[str]:
        """Get agent capabilities."""
        capabilities = [
            "Vector database search",
            "Relevance scoring",
            "Multi-source aggregation",
            "Context ranking"
        ]
        
        if self.graph_service and self.graph_service.is_connected():
            capabilities.append("Knowledge graph queries")
        
        if self.tool_registry:
            capabilities.append("External API searches")
        
        return capabilities
    
    async def process(self, input_data: Dict[str, Any]) -> AgentResult:
        """
        Process retrieval request.
        
        Args:
            input_data: Dict with 'query', 'top_k', 'sources', 'filters'
            
        Returns:
            AgentResult with retrieved information
        """
        query = input_data.get("query", "")
        top_k = input_data.get("top_k", 5)
        sources = input_data.get("sources", ["vector"])  # vector, graph, web
        filters = input_data.get("filters", {})
        
        if not query:
            return self._create_error_result("No query provided")
        
        try:
            all_results = []
            
            # Vector search
            if "vector" in sources:
                vector_results = await self._vector_search(query, top_k, filters)
                all_results.extend(vector_results)
            
            # Graph search
            if "graph" in sources and self.graph_service:
                graph_results = await self._graph_search(query, top_k)
                all_results.extend(graph_results)
            
            # Web search
            if "web" in sources and self.tool_registry:
                web_results = await self._web_search(query, top_k)
                all_results.extend(web_results)
            
            # Rank and deduplicate
            ranked_results = self._rank_results(all_results, query)
            
            # Take top_k
            final_results = ranked_results[:top_k]
            
            return self._create_success_result(
                data={
                    "results": final_results,
                    "total_found": len(all_results),
                    "sources_used": sources,
                    "query": query
                },
                confidence=self._calculate_confidence(final_results),
                metadata={
                    "vector_count": len([r for r in all_results if r.get("source") == "vector"]),
                    "graph_count": len([r for r in all_results if r.get("source") == "graph"]),
                    "web_count": len([r for r in all_results if r.get("source") == "web"])
                }
            )
            
        except Exception as e:
            logger.error(f"Retrieval failed: {e}")
            return self._create_error_result(f"Retrieval failed: {str(e)}")
    
    async def _vector_search(
        self, 
        query: str, 
        top_k: int,
        filters: Dict[str, Any]
    ) -> List[Dict[str, Any]]:
        """
        Search vector database.
        
        Args:
            query: Search query
            top_k: Number of results
            filters: Optional filters
            
        Returns:
            List of search results
        """
        try:
            results = await self.retrieval_service.retrieve_similar_documents(
                query=query,
                top_k=top_k
            )
            
            # Format results
            formatted = []
            for result in results:
                formatted.append({
                    "content": result.get("content", ""),
                    "score": result.get("similarity_score", 0.0),
                    "source": "vector",
                    "metadata": result.get("metadata", {})
                })
            
            return formatted
            
        except Exception as e:
            logger.error(f"Vector search failed: {e}")
            return []
    
    async def _graph_search(self, query: str, top_k: int) -> List[Dict[str, Any]]:
        """
        Search knowledge graph.
        
        Args:
            query: Search query
            top_k: Number of results
            
        Returns:
            List of graph results
        """
        if not self.graph_service or not self.graph_service.is_connected():
            return []
        
        try:
            # Extract entities from query (simplified)
            entities = self._extract_entities(query)
            
            results = []
            for entity in entities[:top_k]:
                related = await self.graph_service.find_related_concepts(entity, limit=3)
                results.append({
                    "content": f"Entity: {entity}, Related: {', '.join([r.get('name', '') for r in related])}",
                    "score": 0.7,  # Fixed score for now
                    "source": "graph",
                    "metadata": {"entity": entity, "related": related}
                })
            
            return results
            
        except Exception as e:
            logger.error(f"Graph search failed: {e}")
            return []
    
    async def _web_search(self, query: str, top_k: int) -> List[Dict[str, Any]]:
        """
        Search web using external tools.
        
        Args:
            query: Search query
            top_k: Number of results
            
        Returns:
            List of web results
        """
        if not self.tool_registry:
            return []
        
        try:
            web_tool = self.tool_registry.get_tool("web_search")
            if not web_tool:
                return []
            
            result = await web_tool.run(query=query)
            
            if result.get("success"):
                web_results = result.get("results", [])[:top_k]
                formatted = []
                for r in web_results:
                    formatted.append({
                        "content": r.get("body", ""),
                        "score": 0.8,  # Fixed score for web results
                        "source": "web",
                        "metadata": {
                            "title": r.get("title", ""),
                            "url": r.get("href", "")
                        }
                    })
                return formatted
            
            return []
            
        except Exception as e:
            logger.error(f"Web search failed: {e}")
            return []
    
    def _extract_entities(self, query: str) -> List[str]:
        """
        Extract entities from query (simplified).
        
        Args:
            query: Query string
            
        Returns:
            List of entities
        """
        # Simple extraction: capitalize words > 3 chars
        words = query.split()
        entities = [w.strip(",.!?") for w in words if len(w) > 3 and w[0].isupper()]
        return entities if entities else [query]
    
    def _rank_results(
        self, 
        results: List[Dict[str, Any]], 
        query: str
    ) -> List[Dict[str, Any]]:
        """
        Rank and deduplicate results.
        
        Args:
            results: List of results from all sources
            query: Original query
            
        Returns:
            Ranked list of results
        """
        # Remove duplicates based on content similarity
        unique_results = []
        seen_content = set()
        
        for result in results:
            content = result.get("content", "")[:100]  # First 100 chars
            if content not in seen_content:
                unique_results.append(result)
                seen_content.add(content)
        
        # Sort by score (descending)
        ranked = sorted(unique_results, key=lambda x: x.get("score", 0.0), reverse=True)
        
        return ranked
    
    def _calculate_confidence(self, results: List[Dict[str, Any]]) -> float:
        """
        Calculate confidence based on result quality.
        
        Args:
            results: Retrieved results
            
        Returns:
            Confidence score (0.0-1.0)
        """
        if not results:
            return 0.0
        
        # Average score of top results
        scores = [r.get("score", 0.0) for r in results]
        avg_score = sum(scores) / len(scores) if scores else 0.0
        
        # Boost if multiple sources
        sources = set(r.get("source") for r in results)
        source_boost = min(len(sources) * 0.1, 0.2)
        
        return min(avg_score + source_boost, 1.0)

