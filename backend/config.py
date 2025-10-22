from pydantic_settings import BaseSettings
from typing import Literal


class Settings(BaseSettings):
    """Application settings and configuration."""
    
    # API Configuration
    api_host: str = "0.0.0.0"
    api_port: int = 8000
    app_name: str = "Cogniverse"
    app_version: str = "3.0.0"
    debug: bool = True
    
    # WEEK 1: Authentication & Security
    secret_key: str = "CHANGE_THIS_IN_PRODUCTION_USE_openssl_rand_hex_32"
    jwt_secret_key: str = "CHANGE_THIS_IN_PRODUCTION_USE_openssl_rand_hex_32"
    jwt_algorithm: str = "HS256"
    jwt_access_token_expire_minutes: int = 30
    jwt_refresh_token_expire_days: int = 7
    password_min_length: int = 8
    
    # LLM Configuration
    gemini_api_key: str = ""
    ollama_host: str = "http://localhost:11434"
    default_model: str = "gemma3:4b"
    
    # Vector DB Configuration
    vector_db_type: Literal["chroma", "faiss"] = "chroma"
    embedding_model: str = "sentence-transformers/all-MiniLM-L6-v2"
    chunk_size: int = 500
    chunk_overlap: int = 50
    
    # Neo4j Graph Database Configuration (v2.0)
    neo4j_uri: str = "bolt://localhost:7687"
    neo4j_username: str = "neo4j"
    neo4j_password: str = "password"
    
    # Storage
    upload_dir: str = "./uploads"
    vector_store_dir: str = "./vector_store"
    database_url: str = "sqlite+aiosqlite:///./cogniverse.db"
    
    # Memory Configuration
    max_conversation_history: int = 10
    enable_memory: bool = True
    
    # Retrieval Configuration
    top_k_documents: int = 5
    similarity_threshold: float = 0.7
    
    # WEEK 3: Advanced RAG
    enable_hybrid_search: bool = True
    enable_reranking: bool = True
    rerank_top_k: int = 3
    enable_query_rewriting: bool = True
    
    # WEEK 4: Multi-Modal
    enable_image_processing: bool = True
    max_image_size_mb: int = 10
    enable_ocr: bool = True
    
    # CORS
    frontend_url: str = "http://localhost:3000"
    
    class Config:
        env_file = ".env"
        case_sensitive = False


settings = Settings()

