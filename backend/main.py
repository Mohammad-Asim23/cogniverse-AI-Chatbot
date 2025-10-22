from fastapi import FastAPI, UploadFile, File, HTTPException, Depends
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse
from pydantic import BaseModel
from typing import List, Optional, Dict, Any
import os
import uvicorn

from config import settings
from role_config.roles import get_all_roles, get_role, get_role_tools
from auth.routes import router as auth_router
from services.document_service import DocumentService
from services.embedding_service import EmbeddingService
from services.retrieval_service import RetrievalService
from services.llm_service import LLMService
from services.context_service import ContextService
from services.memory_service import MemoryService
from services.enhanced_query_service import EnhancedQueryService
from services.session_service import SessionService
from services.graph_service import get_graph_service
from database.db import init_db
from tools.tool_loader import initialize_tools
from tools.tool_registry import get_registry
from agents.agent_orchestrator import AgentOrchestrator

# Initialize FastAPI app
app = FastAPI(
    title="Cogniverse v3.0 API - Full MVP",
    description="Multi-Agent, Multi-Modal, Context-Aware Intelligent Assistant with Authentication",
    version="3.0.0"
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=[settings.frontend_url, "http://localhost:5173", "http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize services
document_service = DocumentService()
embedding_service = EmbeddingService()
retrieval_service = RetrievalService(embedding_service)
llm_service = LLMService()
context_service = ContextService()
memory_service = MemoryService()
session_service = SessionService()
graph_service = get_graph_service()  # v2.0
tool_registry = None  # Will be initialized on startup
agent_orchestrator = None  # Will be initialized on startup

enhanced_query_service = EnhancedQueryService(
    llm_service=llm_service,
    retrieval_service=retrieval_service,
    context_service=context_service,
    memory_service=memory_service
)


# Pydantic models
class QueryRequest(BaseModel):
    query: str
    model: str = "gemini-2.5-flash"
    user_id: Optional[str] = "default_user"
    session_id: Optional[str] = "default_session"
    stream: bool = False
    role: Optional[str] = "general"  # New in v1.5


class QueryResponse(BaseModel):
    answer: str
    sources: List[Dict[str, Any]]
    context_info: Dict[str, Any]
    confidence_score: Optional[float] = None
    suggestions: Optional[List[str]] = None  # New in v1.5


class DocumentUploadResponse(BaseModel):
    filename: str
    document_id: str
    chunks_created: int
    status: str


class ModelInfo(BaseModel):
    name: str
    type: str
    available: bool


@app.on_event("startup")
async def startup_event():
    """Initialize database and create necessary directories."""
    global tool_registry, agent_orchestrator
    
    # Initialize database
    await init_db()
    os.makedirs(settings.upload_dir, exist_ok=True)
    os.makedirs(settings.vector_store_dir, exist_ok=True)
    
    # Initialize v3.0 components (Full MVP)
    print(f"🚀 Initializing Cogniverse v3.0 - Full MVP...")
    
    # Initialize tools
    tool_registry = initialize_tools()
    print(f"  ✅ Loaded {len(tool_registry.get_all_tools())} tools")
    
    # Initialize graph service
    if graph_service.is_connected():
        stats = await graph_service.get_graph_stats()
        print(f"  ✅ Neo4j connected: {stats.get('node_count', 0)} nodes")
    else:
        print(f"  ⚠️  Neo4j not connected (optional)")
    
    # Initialize agent orchestrator
    agent_orchestrator = AgentOrchestrator(
        llm_service=llm_service,
        tool_registry=tool_registry,
        retrieval_service=retrieval_service,
        graph_service=graph_service,
        memory_service=memory_service
    )
    print(f"  ✅ Agent orchestrator initialized")
    
    print(f"✅ Cogniverse v3.0 API started on {settings.api_host}:{settings.api_port}")
    print(f"🔐 Week 1: Authentication system ready")
    print(f"🤖 Week 2: Multi-agent system (coming soon)")
    print(f"🔍 Week 3: Advanced RAG (coming soon)")
    print(f"🎨 Week 4: Multi-modal processing (coming soon)")
    print(f"📋 Current: 10 roles, auth, chat sessions, 6 tools, graph reasoning")
    print(f"🔗 API Docs: http://{settings.api_host}:{settings.api_port}/docs")


# Mount routers
app.include_router(auth_router)  # Week 1: Authentication


@app.get("/")
async def root():
    """Root endpoint."""
    return {
        "name": "Cogniverse v3.0 API - Full MVP",
        "tagline": "Multi-Agent, Multi-Modal, Context-Aware Intelligent Assistant",
        "version": "3.0.0",
        "status": "running",
        "features": [
            "🔐 User authentication & JWT tokens (Week 1)",
            "10 specialized AI roles",
            "Multi-chat session management",
            "Tool-calling capabilities (6 tools)",
            "Contextual understanding with LangChain protection",
            "Memory-powered conversations",
            "Hybrid RAG + Graph reasoning (Neo4j)",
            "API integrations (PubMed, arXiv, Wikipedia, etc.)"
        ],
        "coming_soon": [
            "🤖 Multi-agent system (Week 2)",
            "🔍 Advanced RAG with re-ranking (Week 3)",
            "🎨 Multi-modal processing (images, PDFs, charts) (Week 4)"
        ]
    }


@app.get("/health")
async def health_check():
    """Health check endpoint."""
    return {"status": "healthy", "version": "1.5.0"}


# ============================================================================
# V1.5 ENHANCED QUERY ENDPOINT (Primary)
# ============================================================================

@app.post("/api/query", response_model=QueryResponse)
async def query(request: QueryRequest):
    """
    Enhanced query endpoint with role-based reasoning.
    Works with or without uploaded documents.
    """
    try:
        # Use enhanced query service for v1.5 features
        result = await enhanced_query_service.process_query(
            query=request.query,
            model=request.model,
            user_id=request.user_id,
            session_id=request.session_id,
            role=request.role or "general"
        )
        
        # v2.0: Update session message count
        try:
            await session_service.increment_message_count(request.session_id)
        except Exception as e:
            # Don't fail if session doesn't exist (e.g., old sessions)
            print(f"Warning: Could not update session count: {e}")
        
        return QueryResponse(
            answer=result["answer"],
            sources=result.get("sources", []),
            context_info=result.get("context_info", {}),
            confidence_score=result.get("confidence_score"),
            suggestions=result.get("suggestions", [])
        )
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/query/stream")
async def query_stream(request: QueryRequest):
    """
    Stream the response for a user query.
    """
    async def generate():
        try:
            async for chunk in enhanced_query_service.stream_query(
                query=request.query,
                model=request.model,
                user_id=request.user_id,
                session_id=request.session_id,
                role=request.role or "general"
            ):
                yield f"data: {chunk}\n\n"
                
        except Exception as e:
            yield f"data: Error: {str(e)}\n\n"
    
    return StreamingResponse(generate(), media_type="text/event-stream")


# ============================================================================
# V2.0 ENHANCED QUERY WITH TOOLS
# ============================================================================

@app.post("/api/query/v2")
async def query_v2(
    query: str,
    model: str = "gemini-2.5-flash",
    role: str = "general",
    user_id: str = "default",
    session_id: str = "default",
    use_tools: bool = True
):
    """
    V2.0 enhanced query with tool calling support.
    Automatically selects and executes relevant tools based on query.
    """
    try:
        if not agent_orchestrator or not use_tools:
            # Fallback to standard query
            result = await enhanced_query_service.process_query(
                query=query,
                model=model,
                user_id=user_id,
                session_id=session_id,
                role=role
            )
            return result
        
        # Get tools available for this role
        available_tools = get_role_tools(role)
        
        # Use agent orchestrator with tools
        result = await agent_orchestrator.process_with_tools(
            query=query,
            role=role,
            available_tools=available_tools,
            model=model,
            user_id=user_id,
            session_id=session_id
        )
        
        return result
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/tools")
async def get_available_tools():
    """Get all available tools in the system."""
    if tool_registry:
        return {
            "tools": tool_registry.get_available_tools_info(),
            "count": len(tool_registry.get_all_tools())
        }
    return {"tools": [], "count": 0}


@app.get("/api/tools/role/{role}")
async def get_tools_for_role(role: str):
    """Get tools available for a specific role."""
    tool_names = get_role_tools(role)
    if tool_registry:
        tools = tool_registry.get_tools_for_role(tool_names)
        return {
            "role": role,
            "tools": [t.to_dict() for t in tools]
        }
    return {"role": role, "tools": []}


# ============================================================================
# DOCUMENT MANAGEMENT (Optional - Background Knowledge)
# ============================================================================

@app.post("/api/documents/upload", response_model=DocumentUploadResponse)
async def upload_document(
    file: UploadFile = File(...),
    category: Optional[str] = None
):
    """
    Upload a document to enhance the knowledge base (optional in v1.5).
    Documents are used as background context, not required for queries.
    """
    try:
        # Validate file type
        allowed_extensions = {".pdf", ".txt", ".docx"}
        file_ext = os.path.splitext(file.filename)[1].lower()
        
        if file_ext not in allowed_extensions:
            raise HTTPException(
                status_code=400,
                detail=f"File type {file_ext} not supported. Allowed: {allowed_extensions}"
            )
        
        # Save uploaded file
        file_path = await document_service.save_uploaded_file(file)
        
        # Extract text from document
        text = document_service.extract_text(file_path)
        
        # Chunk the text
        chunks = document_service.chunk_text(text)
        
        # Generate embeddings and store in vector DB
        document_id = await embedding_service.embed_and_store_document(
            document_name=file.filename,
            chunks=chunks,
            metadata={"category": category, "file_path": file_path}
        )
        
        return DocumentUploadResponse(
            filename=file.filename,
            document_id=document_id,
            chunks_created=len(chunks),
            status="success"
        )
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/documents")
async def list_documents():
    """List all uploaded documents."""
    documents = await retrieval_service.list_documents()
    return {"documents": documents}


@app.delete("/api/documents/{document_id}")
async def delete_document(document_id: str):
    """Delete a document from the system."""
    try:
        await retrieval_service.delete_document(document_id)
        return {"status": "success", "message": f"Document {document_id} deleted"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


# ============================================================================
# MODEL & SYSTEM ENDPOINTS
# ============================================================================

@app.get("/api/models", response_model=List[ModelInfo])
async def get_available_models():
    """Get list of available LLM models."""
    models = await llm_service.get_available_models()
    return models


@app.get("/api/stats")
async def get_stats():
    """Get system statistics."""
    stats = await retrieval_service.get_stats()
    stats["version"] = "1.5.0"
    stats["features"] = {
        "roles": 5,
        "memory_enabled": settings.enable_memory,
        "documents_optional": True
    }
    return stats


@app.delete("/api/memory/{user_id}/{session_id}")
async def clear_memory(user_id: str, session_id: str):
    """Clear conversation memory for a specific user session."""
    await memory_service.clear_conversation(user_id, session_id)
    return {"status": "success", "message": "Memory cleared"}


# ============================================================================
# V1.5 NEW ENDPOINTS
# ============================================================================

# ============================================================================
# V2.0 CHAT SESSION MANAGEMENT
# ============================================================================

@app.post("/api/chats/new")
async def create_new_chat(
    user_id: str,
    model: str,
    role: str = "general",
    name: str = "New Chat"
):
    """Create a new chat session."""
    try:
        session = await session_service.create_session(user_id, model, role, name)
        return session
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/chats/list")
async def list_user_chats(user_id: str, limit: int = 50):
    """List all chat sessions for a user."""
    try:
        sessions = await session_service.list_sessions(user_id, limit)
        return {"chats": sessions}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/chats/{session_id}")
async def get_chat_details(session_id: str):
    """Get chat session details and messages."""
    try:
        session = await session_service.get_session(session_id)
        if not session:
            raise HTTPException(status_code=404, detail="Chat session not found")
        
        messages = await session_service.get_session_messages(session_id)
        return {
            "session": session,
            "messages": messages
        }
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.put("/api/chats/{session_id}")
async def update_chat(session_id: str, name: Optional[str] = None):
    """Update chat session (e.g., rename)."""
    try:
        session = await session_service.update_session(session_id, name=name)
        if not session:
            raise HTTPException(status_code=404, detail="Chat session not found")
        return session
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.delete("/api/chats/{session_id}")
async def delete_chat(session_id: str):
    """Delete a chat session and all its messages."""
    try:
        success = await session_service.delete_session(session_id)
        if not success:
            raise HTTPException(status_code=404, detail="Chat session not found")
        return {"status": "success", "message": f"Chat {session_id} deleted"}
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


# ============================================================================
# V2.0 ROLES (10 roles total)
# ============================================================================

@app.get("/api/roles")
async def get_available_roles():
    """Get all available AI roles/personalities (v2.0 - 10 roles)."""
    return {"roles": get_all_roles()}


@app.post("/api/suggest-questions")
async def suggest_questions(query: str, answer: str):
    """Generate suggested follow-up questions (placeholder for future LLM-based suggestions)."""
    # Simple heuristic for now, can be enhanced with LLM later
    suggestions = []
    
    query_lower = query.lower()
    
    if "what" in query_lower or "explain" in query_lower:
        suggestions.extend([
            "Can you provide an example?",
            "How does this work in practice?"
        ])
    
    if "how" in query_lower:
        suggestions.extend([
            "What are the alternatives?",
            "Why is this approach used?"
        ])
    
    suggestions.append("Tell me more about this")
    
    return {"suggestions": suggestions[:3]}


if __name__ == "__main__":
    uvicorn.run(
        "main:app",
        host=settings.api_host,
        port=settings.api_port,
        reload=True
    )
