import os
import uuid
from typing import List, Dict, Any
import numpy as np
from sentence_transformers import SentenceTransformer
import chromadb
from chromadb.config import Settings as ChromaSettings
from config import settings


class EmbeddingService:
    """Service for generating embeddings and managing vector storage."""
    
    def __init__(self):
        self.embedding_model = SentenceTransformer(settings.embedding_model)
        self.vector_db_type = settings.vector_db_type
        
        # Initialize vector database
        if self.vector_db_type == "chroma":
            self._init_chroma()
        elif self.vector_db_type == "faiss":
            self._init_faiss()
    
    def _init_chroma(self):
        """Initialize ChromaDB."""
        os.makedirs(settings.vector_store_dir, exist_ok=True)
        self.chroma_client = chromadb.PersistentClient(
            path=settings.vector_store_dir,
            settings=ChromaSettings(anonymized_telemetry=False)
        )
        self.collection = self.chroma_client.get_or_create_collection(
            name="cogniverse_documents",
            metadata={"hnsw:space": "cosine"}
        )
    
    def _init_faiss(self):
        """Initialize FAISS (simplified version)."""
        # FAISS initialization would go here
        # For v1, we'll focus on ChromaDB
        raise NotImplementedError("FAISS support coming in future version")
    
    def generate_embeddings(self, texts: List[str]) -> np.ndarray:
        """Generate embeddings for a list of texts."""
        embeddings = self.embedding_model.encode(texts, show_progress_bar=False)
        return embeddings
    
    async def embed_and_store_document(
        self,
        document_name: str,
        chunks: List[str],
        metadata: Dict[str, Any] = None
    ) -> str:
        """
        Generate embeddings for document chunks and store in vector DB.
        """
        document_id = str(uuid.uuid4())
        
        # Generate embeddings
        embeddings = self.generate_embeddings(chunks)
        
        # Prepare metadata for each chunk (ChromaDB only accepts str, int, float, bool)
        chunk_ids = [f"{document_id}_{i}" for i in range(len(chunks))]
        
        # Clean metadata - remove None values and ensure valid types
        clean_metadata = {}
        if metadata:
            for key, value in metadata.items():
                if value is not None:
                    if isinstance(value, (str, int, float, bool)):
                        clean_metadata[key] = value
                    else:
                        clean_metadata[key] = str(value)
        
        metadatas = [
            {
                "document_id": document_id,
                "document_name": document_name,
                "chunk_index": i,
                **clean_metadata
            }
            for i in range(len(chunks))
        ]
        
        # Store in ChromaDB
        if self.vector_db_type == "chroma":
            self.collection.add(
                ids=chunk_ids,
                embeddings=embeddings.tolist(),
                documents=chunks,
                metadatas=metadatas
            )
        
        return document_id
    
    def search_similar(
        self,
        query: str,
        top_k: int = 5
    ) -> List[Dict[str, Any]]:
        """
        Search for similar chunks in vector database.
        """
        # Generate query embedding
        query_embedding = self.generate_embeddings([query])[0]
        
        # Search in ChromaDB
        if self.vector_db_type == "chroma":
            results = self.collection.query(
                query_embeddings=[query_embedding.tolist()],
                n_results=top_k,
                include=["documents", "metadatas", "distances"]
            )
            
            # Format results
            formatted_results = []
            for i in range(len(results['ids'][0])):
                formatted_results.append({
                    "id": results['ids'][0][i],
                    "content": results['documents'][0][i],
                    "metadata": results['metadatas'][0][i],
                    "score": 1 - results['distances'][0][i]  # Convert distance to similarity
                })
            
            return formatted_results
        
        return []
    
    def delete_document(self, document_id: str):
        """Delete all chunks of a document from vector DB."""
        if self.vector_db_type == "chroma":
            # Get all chunks with this document_id
            results = self.collection.get(
                where={"document_id": document_id}
            )
            if results['ids']:
                self.collection.delete(ids=results['ids'])
    
    def get_stats(self) -> Dict[str, Any]:
        """Get vector database statistics."""
        if self.vector_db_type == "chroma":
            count = self.collection.count()
            return {
                "total_chunks": count,
                "embedding_model": settings.embedding_model,
                "vector_db_type": self.vector_db_type
            }
        return {}
    
    def list_documents(self) -> List[Dict[str, Any]]:
        """List all documents in vector DB."""
        if self.vector_db_type == "chroma":
            results = self.collection.get()
            
            # Group by document_id
            documents = {}
            for i, metadata in enumerate(results['metadatas']):
                doc_id = metadata['document_id']
                if doc_id not in documents:
                    documents[doc_id] = {
                        "document_id": doc_id,
                        "document_name": metadata['document_name'],
                        "chunk_count": 0,
                        "category": metadata.get('category', 'unknown')
                    }
                documents[doc_id]["chunk_count"] += 1
            
            return list(documents.values())
        
        return []

