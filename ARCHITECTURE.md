# 🏗️ Cogniverse v1 - Architecture Documentation

This document provides a detailed overview of the Cogniverse architecture, design decisions, and technical implementation.

## Table of Contents

1. [System Overview](#system-overview)
2. [Component Architecture](#component-architecture)
3. [Data Flow](#data-flow)
4. [MCP-Inspired Context System](#mcp-inspired-context-system)
5. [RAG Pipeline](#rag-pipeline)
6. [LLM Integration](#llm-integration)
7. [Database Schema](#database-schema)
8. [API Design](#api-design)
9. [Design Decisions](#design-decisions)
10. [Scalability Considerations](#scalability-considerations)

---

## System Overview

Cogniverse v1 is a modular, context-aware RAG (Retrieval-Augmented Generation) assistant built with:

- **Separation of Concerns**: Clear boundaries between components
- **Async-First**: Non-blocking I/O for better performance
- **Modular Design**: Easy to extend and modify
- **MCP-Inspired**: Context layering inspired by Model Context Protocol

```
┌──────────────────────────────────────────────────────────┐
│                    Cogniverse v1                         │
│                                                          │
│  ┌────────────┐         ┌────────────┐                 │
│  │  Frontend  │ ◄─────► │  Backend   │                 │
│  │  (Vue.js)  │   API   │  (FastAPI) │                 │
│  └────────────┘         └──────┬─────┘                 │
│                                 │                        │
│                    ┌────────────┼────────────┐          │
│                    ▼            ▼            ▼          │
│            ┌──────────┐  ┌──────────┐  ┌──────────┐   │
│            │ Vector DB│  │  SQLite  │  │   LLMs   │   │
│            │ (Chroma) │  │(Memory)  │  │ (Ollama) │   │
│            └──────────┘  └──────────┘  └──────────┘   │
└──────────────────────────────────────────────────────────┘
```

---

## Component Architecture

### Backend Services

```
backend/
├── main.py                    # FastAPI application entry point
├── config.py                  # Configuration management
├── database/
│   ├── db.py                 # Database connection
│   └── models.py             # SQLAlchemy models
└── services/
    ├── document_service.py   # Document processing
    ├── embedding_service.py  # Vector embeddings
    ├── retrieval_service.py  # RAG retrieval
    ├── llm_service.py        # LLM integration
    ├── context_service.py    # MCP context router
    └── memory_service.py     # Conversation memory
```

### Service Responsibilities

#### 1. Document Service
**Purpose**: Handle document upload and text extraction

**Responsibilities**:
- Save uploaded files
- Extract text from PDF/TXT/DOCX
- Chunk text with overlap
- Maintain document metadata

**Key Methods**:
```python
async def save_uploaded_file(file: UploadFile) -> str
def extract_text(file_path: str) -> str
def chunk_text(text: str, chunk_size: int, overlap: int) -> List[str]
```

#### 2. Embedding Service
**Purpose**: Generate and store vector embeddings

**Responsibilities**:
- Generate embeddings using sentence-transformers
- Store embeddings in ChromaDB
- Perform similarity search
- Manage document lifecycle

**Key Methods**:
```python
def generate_embeddings(texts: List[str]) -> np.ndarray
async def embed_and_store_document(...) -> str
def search_similar(query: str, top_k: int) -> List[Dict]
def delete_document(document_id: str)
```

#### 3. Retrieval Service
**Purpose**: RAG retrieval logic

**Responsibilities**:
- Orchestrate document retrieval
- Filter by similarity threshold
- Calculate confidence scores
- Aggregate results

**Key Methods**:
```python
async def retrieve(query: str, top_k: int) -> List[Dict]
def calculate_confidence(retrieved_docs: List) -> float
```

#### 4. LLM Service
**Purpose**: Interface with LLM models

**Responsibilities**:
- Route to appropriate model (Gemma/Gemini)
- Build prompts with context
- Stream responses
- Handle errors gracefully

**Key Methods**:
```python
async def generate_answer(context: str, query: str, model: str) -> str
async def stream_answer(...) -> AsyncGenerator[str, None]
async def get_available_models() -> List[Dict]
```

#### 5. Context Service (MCP-Inspired)
**Purpose**: Manage and merge different context layers

**Responsibilities**:
- Build user context
- Build document context
- Retrieve memory context
- Merge all contexts into unified prompt

**Key Methods**:
```python
async def build_user_context(user_id: str, session_id: str) -> Dict
def build_document_context(retrieved_docs: List) -> str
def merge_contexts(...) -> str
```

#### 6. Memory Service
**Purpose**: Conversation memory management

**Responsibilities**:
- Store query-answer pairs
- Retrieve conversation history
- Clear old conversations
- Maintain session context

**Key Methods**:
```python
async def store_interaction(user_id, session_id, query, answer)
async def get_conversation_history(user_id, session_id) -> List[Dict]
async def clear_conversation(user_id, session_id)
```

---

## Data Flow

### Document Upload Flow

```
1. User uploads file via UI
   │
   ▼
2. Frontend sends multipart/form-data to /api/documents/upload
   │
   ▼
3. Document Service saves file and extracts text
   │
   ▼
4. Document Service chunks text (500 chars, 50 overlap)
   │
   ▼
5. Embedding Service generates embeddings (384-dim vectors)
   │
   ▼
6. Embedding Service stores in ChromaDB with metadata
   │
   ▼
7. Response sent to frontend with document_id and chunk count
```

### Query Processing Flow

```
1. User submits query via UI
   │
   ▼
2. Frontend sends POST to /api/query with query + model + session info
   │
   ▼
3. Context Service builds user context (preferences, session)
   │
   ▼
4. Retrieval Service performs vector search
   │  ├─ Generate query embedding
   │  ├─ Search ChromaDB (cosine similarity)
   │  ├─ Filter by threshold (0.7)
   │  └─ Return top-k documents (5)
   │
   ▼
5. Context Service builds document context from retrieved chunks
   │
   ▼
6. Memory Service retrieves conversation history
   │
   ▼
7. Context Service merges all contexts:
   │  System + User + Document + Memory
   │
   ▼
8. LLM Service generates answer
   │  ├─ Build prompt with merged context
   │  ├─ Route to appropriate model (Gemma/Gemini)
   │  └─ Generate response
   │
   ▼
9. Memory Service stores interaction
   │
   ▼
10. Response sent to frontend with:
    ├─ Answer text
    ├─ Source documents
    ├─ Confidence score
    └─ Context info
```

---

## MCP-Inspired Context System

The context system is inspired by the Model Context Protocol (MCP), which provides a structured way to manage different types of context.

### Context Layers

```
┌─────────────────────────────────────────────────┐
│           MERGED CONTEXT (Final Prompt)         │
├─────────────────────────────────────────────────┤
│                                                 │
│  ┌─────────────┐                               │
│  │   SYSTEM    │  Instructions for AI behavior │
│  │  CONTEXT    │  (how to respond, format)     │
│  └─────────────┘                               │
│                                                 │
│  ┌─────────────┐                               │
│  │    USER     │  User preferences, ID, role   │
│  │  CONTEXT    │  (personalization layer)      │
│  └─────────────┘                               │
│                                                 │
│  ┌─────────────┐                               │
│  │  DOCUMENT   │  Retrieved chunks from RAG    │
│  │  CONTEXT    │  (knowledge base)             │
│  └─────────────┘                               │
│                                                 │
│  ┌─────────────┐                               │
│  │   MEMORY    │  Conversation history         │
│  │  CONTEXT    │  (chat continuity)            │
│  └─────────────┘                               │
│                                                 │
└─────────────────────────────────────────────────┘
```

### Context Priority

1. **System Context** (highest priority)
   - Defines AI behavior and constraints
   - Sets output format
   - Provides safety guidelines

2. **Document Context**
   - Most relevant information for current query
   - Scored by similarity
   - Limited to top-k chunks

3. **Memory Context**
   - Recent conversation history
   - Provides continuity
   - Limited to last N interactions

4. **User Context** (lowest priority)
   - User preferences
   - Personalization hints
   - Session metadata

---

## RAG Pipeline

### Embedding Generation

```python
# Model: sentence-transformers/all-MiniLM-L6-v2
# Dimensions: 384
# Similarity: Cosine

Input: "What are the side effects?"
  │
  ▼
Tokenization: [101, 2054, 2024, 1996, 2217, 3896, 1029, 102]
  │
  ▼
Model Inference: BERT-based encoding
  │
  ▼
Output Vector: [0.123, -0.456, 0.789, ..., 0.234]  (384 dims)
```

### Vector Search

```python
# ChromaDB Configuration
collection = client.get_or_create_collection(
    name="cogniverse_documents",
    metadata={"hnsw:space": "cosine"}
)

# Search Process
1. Query embedding generation
2. HNSW index lookup (approximate nearest neighbors)
3. Cosine similarity calculation
4. Return top-k results with scores
5. Filter by threshold (0.7)
```

### Chunking Strategy

```
Document: "Long text about AI..."  (10,000 chars)
  │
  ▼
Chunk 1: chars 0-500      │ Overlap: chars 450-500
Chunk 2: chars 450-950    │ Overlap: chars 450-500 + 900-950
Chunk 3: chars 900-1400   │ Overlap: chars 900-950 + 1350-1400
...
Chunk N: chars 9500-10000

Benefits:
- Preserves context across boundaries
- Improves retrieval accuracy
- Reduces fragmentation
```

---

## LLM Integration

### Model Routing

```python
def select_model(query: str, user_preference: str) -> str:
    """
    Route query to appropriate model
    """
    if user_preference.startswith("gemini"):
        return route_to_gemini(query)
    else:
        return route_to_ollama(query)
```

### Prompt Engineering

```
System Context:
"You are Cogniverse, an intelligent assistant..."

User Context:
"User: john_doe, Preferences: {}"

Document Context:
"[Document 1: research.pdf (relevance: 0.87)]
According to the research, AI models can..."

"[Document 2: methodology.pdf (relevance: 0.82)]
Our methodology involves..."

Memory Context:
"Previous Q: What is RAG?
Previous A: RAG stands for Retrieval-Augmented Generation..."

Current Query:
"How does RAG improve accuracy?"

Generated Prompt:
"[Full merged context]

User Query: How does RAG improve accuracy?

Instructions:
- Provide clear, accurate answer based on context
- Cite sources when possible
- Be concise but comprehensive

Answer:"
```

---

## Database Schema

### SQLite Schema

```sql
-- Conversation History
CREATE TABLE conversation_history (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id VARCHAR NOT NULL,
    session_id VARCHAR NOT NULL,
    query TEXT NOT NULL,
    answer TEXT NOT NULL,
    timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
    metadata JSON,
    INDEX idx_user_session (user_id, session_id)
);

-- User Profiles
CREATE TABLE user_profiles (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id VARCHAR UNIQUE NOT NULL,
    preferences JSON,
    context_data JSON,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    updated_at DATETIME DEFAULT CURRENT_TIMESTAMP
);

-- Document Metadata
CREATE TABLE document_metadata (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    document_id VARCHAR UNIQUE NOT NULL,
    filename VARCHAR NOT NULL,
    file_path VARCHAR NOT NULL,
    category VARCHAR,
    chunk_count INTEGER NOT NULL,
    upload_timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
    metadata JSON
);
```

### ChromaDB Structure

```python
# Collection Metadata
{
    "name": "cogniverse_documents",
    "metadata": {
        "hnsw:space": "cosine",
        "hnsw:construction_ef": 200,
        "hnsw:search_ef": 100
    }
}

# Document Entry
{
    "id": "doc_abc123_chunk_0",
    "embedding": [0.123, -0.456, ..., 0.234],  # 384 dims
    "document": "This is the actual text chunk...",
    "metadata": {
        "document_id": "doc_abc123",
        "document_name": "research.pdf",
        "chunk_index": 0,
        "category": "research"
    }
}
```

---

## API Design

### RESTful Principles

- **Resource-Based**: URLs represent resources (`/documents`, `/query`)
- **HTTP Methods**: GET (read), POST (create), DELETE (remove)
- **Status Codes**: 200 (success), 400 (bad request), 500 (error)
- **JSON Format**: All requests and responses use JSON

### Endpoint Organization

```
/api/
├── documents/          # Document management
│   ├── POST upload    # Upload new document
│   ├── GET list       # List all documents
│   └── DELETE {id}    # Delete document
├── query              # Query processing
│   ├── POST /         # Regular query
│   └── POST /stream   # Streaming query
├── models             # Model management
│   └── GET /          # List available models
├── memory/            # Memory management
│   └── DELETE {u}/{s} # Clear conversation
└── stats              # System statistics
    └── GET /          # Get stats
```

---

## Design Decisions

### Why FastAPI?

- **Performance**: Built on Starlette (async support)
- **Type Safety**: Pydantic models for validation
- **Documentation**: Auto-generated OpenAPI docs
- **Modern**: Python 3.11+ features

### Why ChromaDB?

- **Ease of Use**: Simple API, minimal setup
- **Performance**: Fast similarity search
- **Persistence**: Built-in local storage
- **Embeddings**: Native embedding support

### Why Vue.js?

- **Simplicity**: Easy to learn and use
- **Reactivity**: Efficient DOM updates
- **Composition API**: Modern, flexible component design
- **Lightweight**: Small bundle size

### Why SQLite?

- **Serverless**: No separate DB server needed
- **Async Support**: Works with aiosqlite
- **Sufficient for v1**: Handles memory/metadata well
- **Easy Migration**: Can upgrade to PostgreSQL later

---

## Scalability Considerations

### Current Limitations (v1)

- Single-server deployment
- SQLite for memory (not ideal for high concurrency)
- No caching layer
- No load balancing
- Limited to local vector search

### Future Improvements (v2+)

```
┌──────────────────────────────────────────────┐
│              Load Balancer (Nginx)           │
└──────────┬────────────────────────┬──────────┘
           │                        │
    ┌──────▼──────┐          ┌─────▼──────┐
    │  Backend 1  │          │ Backend 2  │
    │  (FastAPI)  │          │ (FastAPI)  │
    └──────┬──────┘          └─────┬──────┘
           │                        │
    ┌──────▼────────────────────────▼──────┐
    │         PostgreSQL (Primary)         │
    │         PostgreSQL (Replica)         │
    └──────┬──────────────────────┬────────┘
           │                      │
    ┌──────▼──────┐        ┌─────▼──────┐
    │   Redis     │        │  Vector DB │
    │  (Cache)    │        │  (Weaviate)│
    └─────────────┘        └────────────┘
```

### Scaling Strategies

1. **Horizontal Scaling**
   - Multiple FastAPI instances
   - Session affinity or stateless design
   - Distributed vector database

2. **Caching**
   - Redis for embeddings cache
   - Query result caching
   - Model output caching

3. **Database**
   - PostgreSQL for production
   - Read replicas for queries
   - Sharding for very large datasets

4. **Vector DB**
   - Weaviate or Pinecone for scale
   - Distributed indexing
   - GPU acceleration

---

For implementation details, see the source code and inline documentation.

