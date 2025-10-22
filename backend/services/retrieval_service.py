from typing import List, Dict, Any
from services.embedding_service import EmbeddingService
from config import settings


class RetrievalService:
    """Service for retrieving relevant documents using RAG."""
    
    def __init__(self, embedding_service: EmbeddingService):
        self.embedding_service = embedding_service
    
    async def retrieve(
        self,
        query: str,
        top_k: int = None
    ) -> List[Dict[str, Any]]:
        """
        Retrieve relevant documents for a query.
        """
        top_k = top_k or settings.top_k_documents
        
        # Search in vector database
        results = self.embedding_service.search_similar(query, top_k=top_k)
        
        # Filter by similarity threshold
        filtered_results = [
            {
                "content": r["content"],
                "document_name": r["metadata"]["document_name"],
                "document_id": r["metadata"]["document_id"],
                "score": r["score"],
                "metadata": r["metadata"]
            }
            for r in results
            if r["score"] >= settings.similarity_threshold
        ]
        
        return filtered_results
    
    def calculate_confidence(self, retrieved_docs: List[Dict[str, Any]]) -> float:
        """
        Calculate confidence score based on retrieved documents.
        """
        if not retrieved_docs:
            return 0.0
        
        # Average of top scores
        scores = [doc["score"] for doc in retrieved_docs]
        return sum(scores) / len(scores)
    
    async def list_documents(self) -> List[Dict[str, Any]]:
        """List all documents."""
        return self.embedding_service.list_documents()
    
    async def delete_document(self, document_id: str):
        """Delete a document."""
        self.embedding_service.delete_document(document_id)
    
    async def get_stats(self) -> Dict[str, Any]:
        """Get retrieval statistics."""
        return self.embedding_service.get_stats()

