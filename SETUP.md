# 🚀 Cogniverse v1 - Setup Guide

This guide will walk you through setting up Cogniverse v1 from scratch.

## Table of Contents

1. [System Requirements](#system-requirements)
2. [Backend Setup](#backend-setup)
3. [Frontend Setup](#frontend-setup)
4. [Ollama Setup](#ollama-setup)
5. [Gemini API Setup](#gemini-api-setup)
6. [Docker Setup](#docker-setup)
7. [Verification](#verification)

---

## System Requirements

### Minimum Requirements
- **OS**: macOS, Linux, or Windows 10/11
- **RAM**: 8GB (16GB recommended for local models)
- **Disk**: 10GB free space
- **Python**: 3.11 or higher
- **Node.js**: 20 or higher
- **Internet**: Required for initial setup and cloud models

### Software Prerequisites
- Git
- Python 3.11+
- Node.js 20+
- npm or yarn
- Ollama (for local models)
- Docker & Docker Compose (optional)

---

## Backend Setup

### Step 1: Navigate to Backend Directory

```bash
cd cogniverse-v1/backend
```

### Step 2: Create Virtual Environment

**On macOS/Linux:**
```bash
python3 -m venv venv
source venv/bin/activate
```

**On Windows:**
```bash
python -m venv venv
venv\Scripts\activate
```

### Step 3: Install Dependencies

```bash
pip install --upgrade pip
pip install -r requirements.txt
```

This will install:
- FastAPI and Uvicorn
- Document processing libraries (PyPDF2, python-docx)
- Vector database (ChromaDB)
- Embedding models (sentence-transformers)
- LLM integrations (google-generativeai, ollama)
- Database (SQLAlchemy, aiosqlite)

### Step 4: Configure Environment

```bash
cp .env.example .env
```

Edit `.env` file:

```env
# Required Settings
API_HOST=0.0.0.0
API_PORT=8000
OLLAMA_HOST=http://localhost:11434

# Optional: Add Gemini API Key
GEMINI_API_KEY=your_gemini_api_key_here

# Vector DB Settings (defaults are fine)
VECTOR_DB_TYPE=chroma
EMBEDDING_MODEL=sentence-transformers/all-MiniLM-L6-v2
CHUNK_SIZE=500
CHUNK_OVERLAP=50

# Storage Paths
UPLOAD_DIR=./uploads
VECTOR_STORE_DIR=./vector_store
DATABASE_URL=sqlite+aiosqlite:///./cogniverse.db

# Memory Settings
MAX_CONVERSATION_HISTORY=10
ENABLE_MEMORY=true

# Retrieval Settings
TOP_K_DOCUMENTS=5
SIMILARITY_THRESHOLD=0.7

# CORS
FRONTEND_URL=http://localhost:3000
```

### Step 5: Create Required Directories

```bash
mkdir -p uploads vector_store
```

### Step 6: Test Backend

```bash
python main.py
```

You should see:
```
✅ Cogniverse v1 API started on 0.0.0.0:8000
INFO:     Uvicorn running on http://0.0.0.0:8000
```

Visit http://localhost:8000 to verify the API is running.

---

## Frontend Setup

### Step 1: Navigate to Frontend Directory

Open a new terminal:

```bash
cd cogniverse-v1/frontend
```

### Step 2: Install Dependencies

```bash
npm install
```

This will install:
- Vue.js 3
- Vite
- Tailwind CSS
- Axios
- Marked (Markdown parser)

### Step 3: Run Development Server

```bash
npm run dev
```

You should see:
```
  VITE v5.0.12  ready in 500 ms

  ➜  Local:   http://localhost:3000/
  ➜  Network: use --host to expose
```

Visit http://localhost:3000 to see the UI.

---

## Ollama Setup

Ollama provides local LLM capabilities for privacy and offline use.

### Step 1: Install Ollama

**On macOS:**
```bash
brew install ollama
```

**On Linux:**
```bash
curl -fsSL https://ollama.ai/install.sh | sh
```

**On Windows:**
Download from https://ollama.ai/download

### Step 2: Start Ollama Service

**On macOS/Linux:**
```bash
ollama serve
```

**On Windows:**
Ollama runs as a service automatically after installation.

### Step 3: Pull Gemma Model

```bash
ollama pull gemma3:4b
```

This downloads the Gemma 3 4B model (~2.5GB).

### Step 4: Verify Installation

```bash
ollama list
```

You should see:
```
NAME              ID              SIZE      MODIFIED
gemma3:4b         abc123...       2.5 GB    2 minutes ago
```

### Step 5: Test the Model

```bash
ollama run gemma3:4b "Hello, how are you?"
```

---

## Gemini API Setup

Gemini provides powerful cloud-based LLM capabilities.

### Step 1: Get API Key

1. Visit https://makersuite.google.com/app/apikey
2. Sign in with your Google account
3. Click "Create API Key"
4. Copy your API key

### Step 2: Add to Environment

Edit `backend/.env`:

```env
GEMINI_API_KEY=your_actual_api_key_here
```

### Step 3: Test API Key

In the Cogniverse UI:
1. Click "Settings"
2. Select "gemini-pro" from the model dropdown
3. If it shows as "available", your API key is working

---

## Docker Setup

Docker provides an easier way to run both services.

### Step 1: Install Docker

Download and install Docker Desktop from https://www.docker.com/products/docker-desktop

### Step 2: Configure Environment

```bash
cd cogniverse-v1
cp backend/.env.example backend/.env
```

Edit `backend/.env` with your settings.

### Step 3: Build and Run

```bash
docker-compose up -d
```

This will:
- Build backend and frontend images
- Start all services
- Create persistent volumes for data

### Step 4: View Logs

```bash
docker-compose logs -f
```

### Step 5: Stop Services

```bash
docker-compose down
```

---

## Verification

### Backend Health Check

```bash
curl http://localhost:8000/health
```

Expected response:
```json
{"status": "healthy"}
```

### API Documentation

Visit http://localhost:8000/docs for interactive API documentation.

### Frontend Access

Visit http://localhost:3000 to access the UI.

### Test Complete Flow

1. **Upload a document**:
   - Click "Choose File"
   - Select a PDF or TXT file
   - Wait for processing

2. **Ask a question**:
   - Type: "What is this document about?"
   - Press Enter
   - Review the answer and sources

3. **Check settings**:
   - Click "Settings"
   - Verify available models
   - Try switching between models

---

## Common Issues

### Issue: Backend won't start

**Solution 1**: Check if port 8000 is in use
```bash
lsof -i :8000
kill -9 <PID>  # If needed
```

**Solution 2**: Install missing dependencies
```bash
pip install -r requirements.txt
```

### Issue: Ollama connection failed

**Solution 1**: Check if Ollama is running
```bash
curl http://localhost:11434/api/tags
```

**Solution 2**: Restart Ollama
```bash
# macOS/Linux
pkill ollama
ollama serve
```

### Issue: Frontend build errors

**Solution 1**: Clear cache and reinstall
```bash
rm -rf node_modules package-lock.json
npm install
```

**Solution 2**: Check Node version
```bash
node --version  # Should be 20+
nvm install 20  # If using nvm
```

### Issue: Vector DB errors

**Solution**: Clear and reinitialize
```bash
rm -rf backend/vector_store
# Restart backend
```

### Issue: Memory/Database errors

**Solution**: Reset database
```bash
rm backend/cogniverse.db
# Restart backend (will recreate tables)
```

---

## Next Steps

1. **Upload sample documents**: Try PDFs, TXTs, and DOCX files
2. **Experiment with queries**: Test different question types
3. **Compare models**: Try both Gemma (local) and Gemini (cloud)
4. **Check sources**: Review how the system retrieves information
5. **Explore API**: Use http://localhost:8000/docs for API testing

---

## Development Tips

### Hot Reload

Both backend and frontend support hot reload:
- **Backend**: Edit Python files, FastAPI auto-reloads
- **Frontend**: Edit Vue files, Vite auto-reloads

### Debugging

**Backend:**
```python
# Add to any service
import logging
logging.basicConfig(level=logging.DEBUG)
```

**Frontend:**
```javascript
// Add to any component
console.log('Debug:', data)
```

### Testing API with cURL

```bash
# Upload document
curl -X POST "http://localhost:8000/api/documents/upload" \
  -F "file=@document.pdf"

# Query
curl -X POST "http://localhost:8000/api/query" \
  -H "Content-Type: application/json" \
  -d '{"query": "What is this about?", "model": "gemma3:4b"}'
```

---

## Production Deployment

For production deployment, see [DEPLOYMENT.md](DEPLOYMENT.md).

Key considerations:
- Use production WSGI server (Gunicorn)
- Set up HTTPS/SSL
- Configure proper CORS
- Use production database (PostgreSQL)
- Set up monitoring and logging
- Implement rate limiting
- Add authentication

---

## Support

If you encounter issues:

1. Check the logs: `docker-compose logs -f`
2. Verify environment variables in `.env`
3. Ensure all services are running
4. Review the troubleshooting section
5. Open an issue on GitHub

---

**Setup complete! You're ready to use Cogniverse v1 🎉**

