# 🧠 Cogniverse v1 - Context-Aware RAG Assistant

![Version](https://img.shields.io/badge/version-1.0.0-blue)
![Python](https://img.shields.io/badge/python-3.11+-green)
![Vue](https://img.shields.io/badge/vue-3.4+-brightgreen)
![License](https://img.shields.io/badge/license-MIT-orange)

**Cogniverse** is an intelligent, context-aware RAG (Retrieval-Augmented Generation) assistant that helps you interact with your documents using advanced AI models. Built with a modular architecture inspired by Model Context Protocol (MCP), it supports both local (Gemma 3:4b via Ollama) and cloud (Gemini API) models.

## ✨ Features

### 📚 Document Management
- **Multi-format Support**: Upload PDF, TXT, and DOCX files
- **Intelligent Chunking**: Smart text segmentation with overlap for better context
- **Vector Storage**: ChromaDB/FAISS for fast similarity search
- **Document Tracking**: View uploaded documents and their statistics

### 🧠 Advanced RAG Pipeline
- **Semantic Search**: Find relevant information using state-of-the-art embeddings
- **Context Merging**: Combines user context, document context, and conversation memory
- **Confidence Scoring**: Get reliability scores for each answer
- **Source Attribution**: See exactly which documents informed the answer

### 🤖 Flexible LLM Support
- **Local Models**: Gemma 3:4b via Ollama (privacy-first, offline capable)
- **Cloud Models**: Gemini API for more powerful reasoning
- **Model Switching**: Dynamically choose the best model for your query
- **Streaming Responses**: Real-time answer generation

### 💾 Memory System
- **Conversation History**: Maintains context across multiple interactions
- **Session Management**: Organize conversations by user and session
- **Context Awareness**: Leverages past interactions for better answers

### 🎨 Modern UI
- **Clean Interface**: Beautiful Vue.js frontend with Tailwind CSS
- **Responsive Design**: Works on desktop and mobile
- **Real-time Updates**: Instant feedback and streaming responses
- **Source Viewer**: Expandable source citations with relevance scores

## 🏗️ Architecture

```
┌─────────────────────────────┐
│   Frontend (Vue.js)         │
│  - Chat Interface           │
│  - Document Upload          │
│  - Settings Management      │
└──────────┬──────────────────┘
           │
           ▼
┌─────────────────────────────┐
│   Backend API (FastAPI)     │
│  ┌───────────────────────┐  │
│  │ Context Router (MCP)  │  │
│  ├───────────────────────┤  │
│  │ Document Service      │  │
│  │ Embedding Service     │  │
│  │ Retrieval Service     │  │
│  │ LLM Service           │  │
│  │ Memory Service        │  │
│  └───────────────────────┘  │
└──────────┬──────────────────┘
           │
    ┌──────┴──────┐
    ▼             ▼
┌─────────┐   ┌─────────┐
│Vector DB│   │ SQLite  │
│(Chroma) │   │(Memory) │
└─────────┘   └─────────┘
```

## 🚀 Quick Start

### Prerequisites

- Python 3.11+
- Node.js 20+
- Ollama (for local models)
- Docker & Docker Compose (optional)

### Option 1: Local Development

#### 1️⃣ Setup Backend

```bash
cd backend

# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Create .env file
cp .env.example .env

# Edit .env and add your Gemini API key (optional)
# GEMINI_API_KEY=your_api_key_here

# Run the backend
python main.py
```

The backend will start on `http://localhost:8000`

#### 2️⃣ Setup Frontend

```bash
cd frontend

# Install dependencies
npm install

# Run development server
npm run dev
```

The frontend will start on `http://localhost:3000`

#### 3️⃣ Setup Ollama (for local models)

```bash
# Install Ollama from https://ollama.ai

# Pull Gemma model
ollama pull gemma3:4b

# Verify it's running
ollama list
```

### Option 2: Docker

```bash
# Create .env file in backend/
cp backend/.env.example backend/.env

# Edit backend/.env with your settings

# Start all services
docker-compose up -d

# View logs
docker-compose logs -f

# Stop services
docker-compose down
```

## 📖 Usage Guide

### 1. Upload Documents

1. Click the **"Choose File"** button in the sidebar
2. Select a PDF, TXT, or DOCX file
3. Wait for processing (chunking and embedding)
4. Document appears in the list with chunk count

### 2. Ask Questions

1. Type your question in the input box
2. Press Enter or click the send button
3. Watch as the AI retrieves relevant documents
4. Get an answer with source citations and confidence score

### 3. Configure Settings

1. Click **"Settings"** in the header
2. Choose your preferred LLM model:
   - `gemma3:4b` - Local model (fast, private)
   - `gemini-pro` - Cloud model (powerful, requires API key)
3. Set User ID and Session ID for conversation tracking

### 4. View Sources

Each answer includes:
- **Source Documents**: Which documents were used
- **Relevance Scores**: How relevant each source is
- **Confidence Score**: Overall reliability of the answer
- **Context Info**: Model used, number of chunks retrieved

## 🔧 Configuration

### Backend (.env)

```env
# API Configuration
API_HOST=0.0.0.0
API_PORT=8000

# LLM Configuration
GEMINI_API_KEY=your_gemini_api_key_here
OLLAMA_HOST=http://localhost:11434
DEFAULT_MODEL=gemma3:4b

# Vector DB Configuration
VECTOR_DB_TYPE=chroma  # chroma or faiss
EMBEDDING_MODEL=sentence-transformers/all-MiniLM-L6-v2
CHUNK_SIZE=500
CHUNK_OVERLAP=50

# Storage
UPLOAD_DIR=./uploads
VECTOR_STORE_DIR=./vector_store
DATABASE_URL=sqlite+aiosqlite:///./cogniverse.db

# Memory Configuration
MAX_CONVERSATION_HISTORY=10
ENABLE_MEMORY=true

# Retrieval Configuration
TOP_K_DOCUMENTS=5
SIMILARITY_THRESHOLD=0.7

# CORS
FRONTEND_URL=http://localhost:3000
```

## 📚 API Documentation

Once the backend is running, visit:
- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc

### Key Endpoints

#### Document Management
- `POST /api/documents/upload` - Upload a document
- `GET /api/documents` - List all documents
- `DELETE /api/documents/{id}` - Delete a document

#### Query Processing
- `POST /api/query` - Send a query and get an answer
- `POST /api/query/stream` - Stream the response

#### System
- `GET /api/models` - Get available LLM models
- `GET /api/stats` - Get system statistics
- `DELETE /api/memory/{user_id}/{session_id}` - Clear conversation history

## 🎯 Tech Stack

### Backend
- **FastAPI** - Modern, fast web framework
- **SQLAlchemy** - ORM for database operations
- **ChromaDB** - Vector database for embeddings
- **Sentence Transformers** - Embedding generation
- **PyPDF2 & python-docx** - Document parsing
- **Google Generative AI** - Gemini API integration
- **Ollama** - Local model management

### Frontend
- **Vue.js 3** - Progressive JavaScript framework
- **Vite** - Next-generation frontend tooling
- **Tailwind CSS** - Utility-first CSS framework
- **Axios** - HTTP client
- **Marked** - Markdown parser

### Infrastructure
- **Docker** - Containerization
- **SQLite** - Lightweight database for memory
- **Ollama** - Local LLM runtime

## 🔐 Security Considerations

- API keys stored in `.env` (never commit to git)
- CORS configured for frontend-backend communication
- File uploads validated by type and size
- Local models provide privacy (data never leaves your machine)

## 🚧 Roadmap (Future Versions)

### v2.0 Features
- 🔍 **Graph RAG**: Neo4j integration for concept relationships
- 🔄 **Query Rewriting**: Enhanced retrieval with query expansion
- 👥 **Multi-user Support**: User authentication and authorization
- 📊 **Analytics Dashboard**: Query insights and usage statistics
- 🌐 **More LLM Providers**: OpenAI, Anthropic, etc.

### v3.0 Features
- 🧪 **Critic Agent**: Answer validation and fact-checking
- 🔗 **External APIs**: Integration with web search and knowledge bases
- 🎤 **Voice Interface**: Speech-to-text and text-to-speech
- 📱 **Mobile Apps**: iOS and Android applications

## 🐛 Troubleshooting

### Backend Won't Start
```bash
# Check if port 8000 is in use
lsof -i :8000

# Check dependencies
pip list | grep fastapi

# Check logs
python main.py
```

### Ollama Connection Issues
```bash
# Check if Ollama is running
ollama list

# Restart Ollama
ollama serve

# Test connection
curl http://localhost:11434/api/tags
```

### Frontend Build Errors
```bash
# Clear node modules
rm -rf node_modules package-lock.json
npm install

# Check Node version
node --version  # Should be 20+
```

### Vector DB Issues
```bash
# Clear vector store
rm -rf backend/vector_store

# Restart backend to reinitialize
```

## 🤝 Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

1. Fork the repository
2. Create your feature branch (`git checkout -b feature/AmazingFeature`)
3. Commit your changes (`git commit -m 'Add some AmazingFeature'`)
4. Push to the branch (`git push origin feature/AmazingFeature`)
5. Open a Pull Request

## 📄 License

This project is licensed under the MIT License - see the LICENSE file for details.

## 🙏 Acknowledgments

- **Gemma** by Google for the local LLM
- **Gemini** by Google for the cloud LLM
- **ChromaDB** for the vector database
- **FastAPI** for the excellent web framework
- **Vue.js** for the reactive frontend framework

## 📞 Support

For issues and questions:
- Open an issue on GitHub
- Check the documentation at `/docs`
- Review the API documentation at `/api/docs`

---

**Built with ❤️ for the AI community**

*Cogniverse - Making AI accessible, private, and powerful*

