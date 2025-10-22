# 🚀 START HERE - Cogniverse v1

All issues have been fixed! Follow these steps to get started.

## ✅ What Was Fixed

1. **Document Upload Error** - ChromaDB metadata issue resolved
2. **Gemini API Error** - Model names corrected
3. **Frontend Structure** - Refactored into modular components
4. **Dependencies** - All package conflicts resolved

See [FIXES_APPLIED.md](FIXES_APPLIED.md) for details.

---

## 🎯 Quick Start (Recommended)

### Option 1: Use the Automated Script

```bash
cd cogniverse-v1

# Make scripts executable (if not already)
chmod +x start-local.sh stop-local.sh

# Start everything
./start-local.sh
```

This will:
- ✅ Setup Python virtual environment
- ✅ Install all backend dependencies
- ✅ Setup frontend dependencies
- ✅ Check and start Ollama
- ✅ Pull gemma3:4b model if needed
- ✅ Start backend on port 8000
- ✅ Start frontend on port 3000
- ✅ Monitor services

### Option 2: Manual Start

**Terminal 1 - Backend:**
```bash
cd cogniverse-v1/backend

# Activate virtual environment
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install missing dependency
pip install greenlet==3.0.3

# Start backend
python main.py
```

**Terminal 2 - Frontend:**
```bash
cd cogniverse-v1/frontend

# Start frontend
npm run dev
```

**Terminal 3 - Ollama (if not running):**
```bash
ollama serve
```

---

## 📍 Access Points

Once started, access the application at:

- **Frontend UI**: http://localhost:3000
- **Backend API**: http://localhost:8000
- **API Documentation**: http://localhost:8000/docs

---

## 🧪 Test the Fixes

### 1. Test Document Upload (Fixed!)

1. Open http://localhost:3000
2. Click "📎 Choose File"
3. Upload a PDF, TXT, or DOCX file
4. **Should succeed without metadata errors** ✅

### 2. Test Gemini API (Fixed!)

1. Make sure `GEMINI_API_KEY` is set in `backend/.env`
2. Click "⚙️ Settings"
3. Select "gemini-1.5-flash" or "gemini-1.5-pro-latest"
4. Ask a question
5. **Should get response without 404 errors** ✅

### 3. Test New Frontend Structure (Improved!)

Navigate through the UI:
- ✅ Document sidebar loads properly
- ✅ Chat interface works smoothly
- ✅ Settings modal opens correctly
- ✅ Messages display with sources
- ✅ Settings persist across page reloads

---

## 🎨 New Frontend Structure

The frontend is now properly organized:

```
frontend/src/
├── components/
│   ├── ChatInput.vue          # Message input
│   ├── ChatMessage.vue        # Message display
│   ├── DocumentSidebar.vue    # Document management
│   ├── LoadingIndicator.vue   # Loading state
│   └── SettingsModal.vue      # Settings
├── services/
│   └── api.js                 # API client
├── utils/
│   ├── markdown.js            # Formatting
│   └── storage.js             # Persistence
└── App.vue                    # Main app (cleaner!)
```

---

## ⚙️ Configuration

### Backend Environment (.env)

Ensure `backend/.env` exists and contains:

```env
API_HOST=0.0.0.0
API_PORT=8000

# Add your Gemini API key here (optional, for cloud models)
GEMINI_API_KEY=your_actual_api_key_here

OLLAMA_HOST=http://localhost:11434
DEFAULT_MODEL=gemma3:4b

VECTOR_DB_TYPE=chroma
EMBEDDING_MODEL=sentence-transformers/all-MiniLM-L6-v2
CHUNK_SIZE=500
CHUNK_OVERLAP=50

UPLOAD_DIR=./uploads
VECTOR_STORE_DIR=./vector_store
DATABASE_URL=sqlite+aiosqlite:///./cogniverse.db

MAX_CONVERSATION_HISTORY=10
ENABLE_MEMORY=true

TOP_K_DOCUMENTS=5
SIMILARITY_THRESHOLD=0.7

FRONTEND_URL=http://localhost:3000
```

### Get Gemini API Key (Optional)

1. Visit https://makersuite.google.com/app/apikey
2. Sign in with Google
3. Click "Create API Key"
4. Copy and paste into `backend/.env`

---

## 🛑 Stopping Services

### If using start-local.sh:
```bash
./stop-local.sh
```

### If started manually:
```bash
# Press Ctrl+C in each terminal
# Or kill processes:
lsof -ti:8000 | xargs kill -9  # Backend
lsof -ti:3000 | xargs kill -9  # Frontend
```

---

## 📚 Usage Examples

### 1. Upload Your First Document

1. Prepare a document (PDF, TXT, or DOCX)
2. Click "📎 Choose File" in the sidebar
3. Select your file
4. Wait for processing (~5-15 seconds)
5. Document appears in the list!

### 2. Ask Your First Question

1. Type in the input box: "What is this document about?"
2. Press Enter or click 📤
3. View the answer with:
   - Full response
   - Source documents cited
   - Confidence score
   - Retrieved chunks count

### 3. Switch Models

**For local (private) inference:**
- Select "gemma3:4b" in Settings
- Requires Ollama to be running
- Completely private, offline capable

**For powerful cloud inference:**
- Select "gemini-1.5-flash" or "gemini-1.5-pro-latest"
- Requires API key in .env
- More powerful, better at complex queries

### 4. View API Documentation

Visit http://localhost:8000/docs for:
- Interactive API testing
- Request/response examples
- All available endpoints

---

## 🐛 Troubleshooting

### Backend won't start
```bash
# Check Python version
python3 --version  # Should be 3.11+

# Reinstall dependencies
cd backend
pip install -r requirements.txt
```

### Frontend won't start
```bash
# Check Node version
node --version  # Should be 20+

# Reinstall dependencies
cd frontend
rm -rf node_modules
npm install
```

### Ollama not found
```bash
# Install Ollama
brew install ollama  # macOS
# or download from https://ollama.ai

# Start Ollama
ollama serve

# Pull model
ollama pull gemma3:4b
```

### Document upload still fails
```bash
# Check backend logs
# Look for specific error messages
# Ensure files are under 100MB
# Try a simple .txt file first
```

---

## 📖 Documentation

- **README.md** - Complete project overview
- **FIXES_APPLIED.md** - All fixes detailed
- **QUICKSTART.md** - 5-minute tutorial
- **SETUP.md** - Detailed setup guide
- **API_EXAMPLES.md** - API usage examples
- **ARCHITECTURE.md** - Technical deep dive
- **frontend/README.md** - Frontend structure

---

## ✨ What to Try

1. **Upload multiple documents** - Build a knowledge base
2. **Ask cross-document questions** - "Compare the findings"
3. **Check confidence scores** - See how certain answers are
4. **Review sources** - Verify which documents were used
5. **Switch models** - Compare local vs cloud performance
6. **Clear chat** - Start fresh conversations
7. **Check stats** - View total chunks and system info

---

## 🎉 You're All Set!

Everything is fixed and ready to use. The application now has:

✅ Working document upload (no metadata errors)
✅ Working Gemini API (correct model names)
✅ Clean, modular frontend (proper architecture)
✅ Improved scripts (automated setup)
✅ Better error handling
✅ Persistent settings

**Start with:** `./start-local.sh`

**Enjoy using Cogniverse v1! 🧠✨**

---

## 💬 Need Help?

1. Check the logs in `logs/` directory
2. Review error messages carefully
3. Consult the documentation files
4. Check backend terminal for errors
5. Check frontend console (F12) for errors

**Pro tip**: Use `./verify.sh` to check system health before starting.

