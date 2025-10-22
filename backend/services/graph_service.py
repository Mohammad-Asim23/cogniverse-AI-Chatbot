"""
Neo4j Graph Service for Cogniverse v2.0
Manages graph database operations for knowledge representation.
"""

from typing import List, Dict, Any, Optional
import logging
from neo4j import GraphDatabase
from neo4j.exceptions import ServiceUnavailable
import os

logger = logging.getLogger(__name__)


class GraphService:
    """
    Service for interacting with Neo4j graph database.
    Handles entity storage, relationship creation, and graph queries.
    """
    
    def __init__(self):
        self.uri = os.getenv("NEO4J_URI", "bolt://localhost:7687")
        self.username = os.getenv("NEO4J_USERNAME", "neo4j")
        self.password = os.getenv("NEO4J_PASSWORD", "password")
        self.driver = None
        self.connected = False
    
    def connect(self):
        """Connect to Neo4j database."""
        try:
            self.driver = GraphDatabase.driver(
                self.uri,
                auth=(self.username, self.password)
            )
            # Test connection
            with self.driver.session() as session:
                session.run("RETURN 1")
            self.connected = True
            logger.info(f"Connected to Neo4j at {self.uri}")
        except ServiceUnavailable as e:
            logger.warning(f"Neo4j not available at {self.uri}: {str(e)}")
            self.connected = False
        except Exception as e:
            logger.error(f"Failed to connect to Neo4j: {str(e)}")
            self.connected = False
    
    def close(self):
        """Close Neo4j connection."""
        if self.driver:
            self.driver.close()
            self.connected = False
            logger.info("Closed Neo4j connection")
    
    def is_connected(self) -> bool:
        """Check if connected to Neo4j."""
        return self.connected
    
    async def create_entity(
        self,
        label: str,
        properties: Dict[str, Any],
        entity_id: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Create or update an entity node in the graph.
        """
        if not self.connected:
            logger.warning("Neo4j not connected. Skipping entity creation.")
            return {"success": False, "error": "Neo4j not connected"}
        
        try:
            with self.driver.session() as session:
                # Use entity_id as unique identifier
                if entity_id:
                    properties["entity_id"] = entity_id
                
                # Merge creates or updates
                result = session.run(
                    f"MERGE (n:{label} {{entity_id: $entity_id}}) "
                    "SET n += $props "
                    "RETURN n",
                    entity_id=entity_id or properties.get("name", "unknown"),
                    props=properties
                )
                
                record = result.single()
                if record:
                    return {"success": True, "node": dict(record["n"])}
                return {"success": False, "error": "Node creation failed"}
                
        except Exception as e:
            logger.error(f"Error creating entity: {str(e)}")
            return {"success": False, "error": str(e)}
    
    async def create_relationship(
        self,
        from_id: str,
        to_id: str,
        relationship_type: str,
        properties: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """
        Create a relationship between two entities.
        """
        if not self.connected:
            return {"success": False, "error": "Neo4j not connected"}
        
        try:
            with self.driver.session() as session:
                props = properties or {}
                
                result = session.run(
                    f"MATCH (a {{entity_id: $from_id}}), (b {{entity_id: $to_id}}) "
                    f"MERGE (a)-[r:{relationship_type}]->(b) "
                    "SET r += $props "
                    "RETURN r",
                    from_id=from_id,
                    to_id=to_id,
                    props=props
                )
                
                record = result.single()
                if record:
                    return {"success": True, "relationship": dict(record["r"])}
                return {"success": False, "error": "Relationship creation failed"}
                
        except Exception as e:
            logger.error(f"Error creating relationship: {str(e)}")
            return {"success": False, "error": str(e)}
    
    async def find_related_entities(
        self,
        entity_id: str,
        relationship_type: Optional[str] = None,
        depth: int = 1
    ) -> List[Dict[str, Any]]:
        """
        Find entities related to a given entity.
        """
        if not self.connected:
            return []
        
        try:
            with self.driver.session() as session:
                if relationship_type:
                    query = (
                        f"MATCH (start {{entity_id: $entity_id}})"
                        f"-[r:{relationship_type}*1..{depth}]-(related) "
                        "RETURN DISTINCT related, r"
                    )
                else:
                    query = (
                        f"MATCH (start {{entity_id: $entity_id}})"
                        f"-[r*1..{depth}]-(related) "
                        "RETURN DISTINCT related"
                    )
                
                result = session.run(query, entity_id=entity_id)
                
                entities = []
                for record in result:
                    entities.append(dict(record["related"]))
                
                return entities
                
        except Exception as e:
            logger.error(f"Error finding related entities: {str(e)}")
            return []
    
    async def search_entities(
        self,
        label: Optional[str] = None,
        properties: Optional[Dict[str, Any]] = None
    ) -> List[Dict[str, Any]]:
        """
        Search for entities matching criteria.
        """
        if not self.connected:
            return []
        
        try:
            with self.driver.session() as session:
                if label and properties:
                    # Search specific label with properties
                    where_clauses = [f"n.{key} = ${key}" for key in properties.keys()]
                    where_str = " AND ".join(where_clauses)
                    query = f"MATCH (n:{label}) WHERE {where_str} RETURN n"
                    result = session.run(query, **properties)
                elif label:
                    # Search by label only
                    query = f"MATCH (n:{label}) RETURN n LIMIT 100"
                    result = session.run(query)
                else:
                    # Return all nodes (limited)
                    query = "MATCH (n) RETURN n LIMIT 100"
                    result = session.run(query)
                
                entities = []
                for record in result:
                    entities.append(dict(record["n"]))
                
                return entities
                
        except Exception as e:
            logger.error(f"Error searching entities: {str(e)}")
            return []
    
    async def execute_cypher(self, query: str, parameters: Optional[Dict] = None) -> List[Dict]:
        """
        Execute a custom Cypher query.
        """
        if not self.connected:
            return []
        
        try:
            with self.driver.session() as session:
                result = session.run(query, parameters or {})
                return [dict(record) for record in result]
        except Exception as e:
            logger.error(f"Error executing Cypher query: {str(e)}")
            return []
    
    async def get_graph_stats(self) -> Dict[str, Any]:
        """Get statistics about the graph."""
        if not self.connected:
            return {"connected": False}
        
        try:
            with self.driver.session() as session:
                # Count nodes
                node_result = session.run("MATCH (n) RETURN count(n) as count")
                node_count = node_result.single()["count"]
                
                # Count relationships
                rel_result = session.run("MATCH ()-[r]->() RETURN count(r) as count")
                rel_count = rel_result.single()["count"]
                
                # Get labels
                label_result = session.run("CALL db.labels()")
                labels = [record["label"] for record in label_result]
                
                return {
                    "connected": True,
                    "node_count": node_count,
                    "relationship_count": rel_count,
                    "labels": labels
                }
        except Exception as e:
            logger.error(f"Error getting graph stats: {str(e)}")
            return {"connected": False, "error": str(e)}


# Global instance
_graph_service = None


def get_graph_service() -> GraphService:
    """Get the global graph service instance."""
    global _graph_service
    if _graph_service is None:
        _graph_service = GraphService()
        _graph_service.connect()
    return _graph_service

