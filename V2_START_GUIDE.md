# 🚀 Cogniverse v2.0 - Complete Start Guide

## ✅ **What's Fixed:**

### Backend Fixes:
1. ✅ **Database Schema** - Reset with v2.0 schema (chat_sessions, updated conversation_history)
2. ✅ **10 Roles** - All roles integrated (general, research, tutor, analyst, creative, healthcare, code, legal, business, academic)
3. ✅ **Chat Sessions** - Full session management with auto-create on role/model switch
4. ✅ **Tool System** - 6 free tools implemented (web_search, wikipedia, pubmed, arxiv, stackoverflow, calculator)
5. ✅ **Neo4j Integration** - Graph service ready (optional if Neo4j is running)
6. ✅ **Agent Orchestrator** - Smart tool selection and execution

### Frontend Fixes:
1. ✅ **v2.0 UI** - Updated to show v2.0 branding
2. ✅ **10 Roles** - All roles available in dropdown
3. ✅ **Auto-Create Chats** - New chat session when role/model changes
4. ✅ **Chat API Integration** - Uses v2.0 chat endpoints

---

## 🎯 **How to Start:**

### 1. **Stop any running backend**
```bash
cd "/Users/mac/dev/AI/Advanced GenAI/cogniverse-v1/backend"

# Kill any running processes
ps aux | grep "python main.py" | grep -v grep | awk '{print $2}' | xargs kill -9
```

### 2. **Start Backend (in ai-tutorial env)**
```bash
# Make sure you're in ai-tutorial conda environment
conda activate ai-tutorial

# Navigate to backend
cd "/Users/mac/dev/AI/Advanced GenAI/cogniverse-v1/backend"

# Start backend
python main.py
```

**Expected output:**
```
🔧 Initializing Cogniverse v2.0...
  ✅ Loaded 6 tools
  ✅ Neo4j connected: 0 nodes (or ⚠️ not connected)
  ✅ Agent orchestrator initialized
✅ Cogniverse v2.0 API started on 0.0.0.0:8000
📋 Features: 10 roles, chat sessions, 6 tools, graph reasoning
```

### 3. **Start Frontend** (in a new terminal)
```bash
cd "/Users/mac/dev/AI/Advanced GenAI/cogniverse-v1/frontend"

# Install dependencies if needed
npm install

# Start dev server
npm run dev
```

**Frontend will be available at:** `http://localhost:5173`

---

## 🧪 **Testing:**

### Test 1: Backend Health Check
```bash
curl http://localhost:8000/
```

**Expected:** JSON with v2.0 info and features.

### Test 2: List Available Roles
```bash
curl http://localhost:8000/api/roles
```

**Expected:** Array of 10 roles with details.

### Test 3: Create a New Chat
```bash
curl -X POST "http://localhost:8000/api/chats/new?user_id=test_user&model=gemini-2.5-flash&role=general&name=My%20First%20Chat"
```

**Expected:** New chat session JSON with `id`, `name`, `model`, `role`.

### Test 4: Send a Query
```bash
curl -X POST http://localhost:8000/api/query \
  -H "Content-Type: application/json" \
  -d '{
    "query": "What is quantum computing?",
    "model": "gemini-2.5-flash",
    "user_id": "test_user",
    "session_id": "test_session",
    "role": "general"
  }'
```

**Expected:** JSON with `answer`, `sources`, `confidence_score`, `suggestions`.

### Test 5: Frontend Testing
1. Open `http://localhost:5173`
2. You should see "Welcome to Cogniverse v2.0"
3. Role dropdown should have **10 roles**
4. Type a question and send
5. **Switch role** → Should create new chat automatically
6. **Switch model** in settings → Should create new chat automatically

---

## 🔧 **Environment Variables:**

Create `/backend/.env` with your API keys:

```bash
# Required for Gemini models
GEMINI_API_KEY=your_gemini_api_key_here

# Optional (for Neo4j if running)
NEO4J_URI=bolt://localhost:7687
NEO4J_USERNAME=neo4j
NEO4J_PASSWORD=your_password

# Optional (for enhanced tool features)
PUBMED_EMAIL=your_email@example.com  # Required for PubMed API
```

---

## 🛠️ **Troubleshooting:**

### Problem: "Address already in use" (port 8000)
**Solution:**
```bash
lsof -ti:8000 | xargs kill -9
python main.py
```

### Problem: "sqlite3.OperationalError: no such column: conversation_history.chat_session_id"
**Solution:**
```bash
cd backend
./reset_db.sh  # This backs up old DB and removes it
python main.py  # This will create new DB with correct schema
```

### Problem: Frontend shows "v1.5" instead of "v2.0"
**Solution:** Clear browser cache or hard reload (Ctrl+Shift+R / Cmd+Shift+R)

### Problem: "ModuleNotFoundError: No module named 'pydantic_settings'"
**Solution:**
```bash
conda activate ai-tutorial
pip install -r requirements.txt
```

### Problem: Gemini API errors
**Solution:** Make sure your `.env` has a valid `GEMINI_API_KEY` for Gemini 2.5 models.

---

## 📊 **v2.0 Features:**

### 10 Specialized Roles:
1. 💬 **General Assistant** - General-purpose AI
2. 🔬 **Research Expert** - Academic research (uses PubMed, arXiv)
3. 👨‍🏫 **AI Tutor** - Educational explanations
4. 📊 **Data Analyst** - Data analysis and insights
5. 🎨 **Creative Writer** - Creative content generation
6. ⚕️ **Healthcare Assistant** - Medical information (uses PubMed)
7. 💻 **Code Assistant** - Programming help (uses Stack Overflow)
8. ⚖️ **Legal Advisor** - Legal information
9. 💼 **Business Consultant** - Business strategy
10. 🎓 **Academic Researcher** - Academic writing (uses arXiv, PubMed)

### 6 Free Tools:
1. **Web Search** (DuckDuckGo) - General web search
2. **Wikipedia** - Encyclopedia lookups
3. **PubMed** - Medical research papers
4. **arXiv** - Scientific preprints
5. **Stack Overflow** - Programming Q&A
6. **Calculator** - Math calculations

### Chat Session Management:
- Multiple chat threads per user
- Auto-create new chat when role/model changes
- Chat history preserved per session
- List/view/delete chats

### Agent Orchestrator:
- Automatically selects appropriate tools
- Tool calling based on query intent
- Hybrid RAG (vector + graph + tool results)
- Context-aware responses

---

## 🎉 **You're Ready!**

**Start Backend:**
```bash
conda activate ai-tutorial
cd "/Users/mac/dev/AI/Advanced GenAI/cogniverse-v1/backend"
python main.py
```

**Start Frontend:**
```bash
cd "/Users/mac/dev/AI/Advanced GenAI/cogniverse-v1/frontend"
npm run dev
```

**Open:** `http://localhost:5173` and enjoy Cogniverse v2.0! 🚀

---

## 📝 **Next Steps:**

1. Add more tools (paid APIs, custom integrations)
2. Implement chat sidebar UI for multiple chats
3. Add multi-modal support (images, PDFs)
4. Enhance agent reasoning with graph queries
5. Add user authentication
6. Deploy to production

**Enjoy your intelligent AI assistant!** 🧠✨

