"""
Graph Reasoning using Neo4j for relationship-based queries.
Week 3: Advanced RAG
"""

from typing import List, Dict, Any, Optional
from services.graph_service import Neo4jGraphService
import logging

logger = logging.getLogger(__name__)


class GraphReasoner:
    """
    Advanced graph reasoning and relationship queries.
    
    Features:
    - Shortest path finding
    - Relationship traversal
    - Concept clustering
    - Temporal reasoning
    - Multi-hop queries
    """
    
    def __init__(self, graph_service: Neo4jGraphService):
        """
        Initialize Graph Reasoner.
        
        Args:
            graph_service: Neo4j graph service
        """
        self.graph_service = graph_service
    
    async def find_shortest_path(
        self,
        entity1: str,
        entity2: str,
        max_hops: int = 5
    ) -> Dict[str, Any]:
        """
        Find shortest path between two entities.
        
        Args:
            entity1: Start entity
            entity2: End entity
            max_hops: Maximum path length
            
        Returns:
            Path information
        """
        if not self.graph_service.is_connected():
            logger.warning("Graph service not connected")
            return {"path": None, "length": 0}
        
        try:
            query = f"""
            MATCH path = shortestPath(
                (a)-[*..{max_hops}]-(b)
            )
            WHERE a.name = '{entity1}' AND b.name = '{entity2}'
            RETURN path, length(path) as pathLength
            LIMIT 1
            """
            
            result = await self.graph_service.run_query(query)
            
            if result:
                return {
                    "path": result,
                    "length": len(result) if isinstance(result, list) else 0,
                    "entities": [entity1, entity2]
                }
            
            return {"path": None, "length": 0}
            
        except Exception as e:
            logger.error(f"Path finding failed: {e}")
            return {"path": None, "length": 0, "error": str(e)}
    
    async def find_related_concepts(
        self,
        entity: str,
        relationship_types: Optional[List[str]] = None,
        max_depth: int = 2,
        limit: int = 10
    ) -> List[Dict[str, Any]]:
        """
        Find concepts related to given entity.
        
        Args:
            entity: Central entity
            relationship_types: Specific relationship types to follow
            max_depth: Maximum traversal depth
            limit: Maximum results
            
        Returns:
            List of related concepts
        """
        if not self.graph_service.is_connected():
            return []
        
        try:
            # Build relationship filter
            rel_filter = ""
            if relationship_types:
                rel_filter = "|".join(relationship_types)
                rel_filter = f":{rel_filter}"
            
            query = f"""
            MATCH (start)-[r{rel_filter}*1..{max_depth}]-(related)
            WHERE start.name = '{entity}'
            RETURN DISTINCT related.name as name, 
                   labels(related) as labels,
                   length(r) as distance
            ORDER BY distance
            LIMIT {limit}
            """
            
            result = await self.graph_service.run_query(query)
            
            if isinstance(result, list):
                return result
            
            return []
            
        except Exception as e:
            logger.error(f"Related concepts query failed: {e}")
            return []
    
    async def find_common_neighbors(
        self,
        entity1: str,
        entity2: str,
        limit: int = 5
    ) -> List[Dict[str, Any]]:
        """
        Find entities connected to both given entities.
        
        Args:
            entity1: First entity
            entity2: Second entity
            limit: Maximum results
            
        Returns:
            List of common neighbors
        """
        if not self.graph_service.is_connected():
            return []
        
        try:
            query = f"""
            MATCH (a)-[]-(common)-[]-(b)
            WHERE a.name = '{entity1}' AND b.name = '{entity2}'
            RETURN DISTINCT common.name as name,
                   labels(common) as labels
            LIMIT {limit}
            """
            
            result = await self.graph_service.run_query(query)
            
            if isinstance(result, list):
                return result
            
            return []
            
        except Exception as e:
            logger.error(f"Common neighbors query failed: {e}")
            return []
    
    async def cluster_concepts(
        self,
        entities: List[str],
        similarity_threshold: float = 0.7
    ) -> Dict[str, List[str]]:
        """
        Cluster related concepts together.
        
        Args:
            entities: List of entities to cluster
            similarity_threshold: Similarity threshold
            
        Returns:
            Dictionary of clusters
        """
        if not self.graph_service.is_connected():
            return {}
        
        # Simple clustering: group by shared connections
        clusters = {}
        
        for entity in entities:
            related = await self.find_related_concepts(entity, max_depth=1, limit=5)
            
            # Find best matching cluster
            best_cluster = None
            best_overlap = 0
            
            for cluster_id, cluster_members in clusters.items():
                overlap = len(set([r.get("name") for r in related]).intersection(cluster_members))
                if overlap > best_overlap:
                    best_overlap = overlap
                    best_cluster = cluster_id
            
            # Add to cluster or create new
            if best_cluster and best_overlap > 0:
                clusters[best_cluster].append(entity)
            else:
                clusters[f"cluster_{len(clusters)}"] = [entity]
        
        return clusters
    
    async def reason_over_path(
        self,
        entity1: str,
        entity2: str
    ) -> str:
        """
        Generate natural language reasoning about connection between entities.
        
        Args:
            entity1: First entity
            entity2: Second entity
            
        Returns:
            Reasoning text
        """
        path_info = await self.find_shortest_path(entity1, entity2)
        
        if not path_info.get("path"):
            return f"No direct connection found between {entity1} and {entity2}."
        
        path_length = path_info.get("length", 0)
        
        if path_length == 0:
            return f"{entity1} and {entity2} are the same entity."
        elif path_length == 1:
            return f"{entity1} is directly connected to {entity2}."
        elif path_length == 2:
            return f"{entity1} and {entity2} are connected through 1 intermediate concept."
        else:
            return f"{entity1} and {entity2} are connected through {path_length - 1} intermediate concepts."
    
    async def multi_hop_query(
        self,
        start_entity: str,
        target_property: str,
        max_hops: int = 3
    ) -> List[Dict[str, Any]]:
        """
        Perform multi-hop query to find entities with target property.
        
        Args:
            start_entity: Starting entity
            target_property: Property to find
            max_hops: Maximum hops
            
        Returns:
            List of matching entities
        """
        if not self.graph_service.is_connected():
            return []
        
        try:
            query = f"""
            MATCH path = (start)-[*1..{max_hops}]-(target)
            WHERE start.name = '{start_entity}' 
              AND exists(target.{target_property})
            RETURN DISTINCT target.name as name,
                   target.{target_property} as value,
                   length(path) as distance
            ORDER BY distance
            LIMIT 10
            """
            
            result = await self.graph_service.run_query(query)
            
            if isinstance(result, list):
                return result
            
            return []
            
        except Exception as e:
            logger.error(f"Multi-hop query failed: {e}")
            return []

