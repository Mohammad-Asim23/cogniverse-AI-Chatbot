# 🛠️ Cogniverse v2.0 - Tools & API Configuration

## 📊 **Tools Overview**

Cogniverse v2.0 includes **6 free tools** that work with different roles. Here's what you need to know:

---

## ✅ **Tools That DON'T Need API Keys** (Ready to Use!)

### 1. **Web Search** 🌐
- **Uses:** DuckDuckGo API (free, no key required)
- **What it does:** General web search for current information
- **Available for:** All roles
- **Configuration:** None needed! ✅

### 2. **Wikipedia Search** 📚
- **Uses:** Wikipedia API (free, no key required)
- **What it does:** Fetches summaries from Wikipedia
- **Available for:** All roles
- **Configuration:** None needed! ✅

### 3. **Stack Overflow Search** 💻
- **Uses:** Stack Exchange API (free, no key required)
- **What it does:** Searches programming Q&A
- **Available for:** Code Assistant, Academic Researcher
- **Configuration:** None needed! ✅

### 4. **Calculator** 🧮
- **Uses:** Python built-in (no API)
- **What it does:** Mathematical calculations
- **Available for:** All roles
- **Configuration:** None needed! ✅

---

## ⚠️ **Tools That NEED Configuration**

### 5. **PubMed Search** ⚕️
- **Uses:** NCBI E-utilities API (free, but needs email)
- **What it does:** Medical research papers
- **Available for:** Healthcare Assistant, Research Expert, Academic Researcher
- **Configuration Required:**
  ```bash
  # Add to backend/.env
  PUBMED_EMAIL=your_email@example.com
  ```
- **Why email?** NCBI requires it to contact you if there's an issue with your API usage
- **Is it free?** YES! Completely free, just needs email registration
- **How to get it:** Just use any valid email address

### 6. **arXiv Search** 🎓
- **Uses:** arXiv API (free, no key required)
- **What it does:** Scientific preprints (physics, CS, math, etc.)
- **Available for:** Research Expert, Academic Researcher
- **Configuration:** None needed! ✅
- **Note:** Works out of the box, but can be slow sometimes

---

## 🔑 **Required API Key: Gemini**

### **Google Gemini API** (For Cloud Models)
- **Required for:** Gemini 2.5 Flash, Gemini 2.5 Pro models
- **How to get:**
  1. Go to [Google AI Studio](https://makersuite.google.com/app/apikey)
  2. Sign in with Google account
  3. Click "Create API Key"
  4. Copy the key
  
- **Add to `.env`:**
  ```bash
  GEMINI_API_KEY=your_gemini_api_key_here
  ```

- **Free Tier:**
  - 60 requests per minute
  - 1,500 requests per day
  - Perfect for development and testing!

---

## 📝 **Complete .env Configuration**

Create `/backend/.env` with:

```bash
# ============================================
# REQUIRED: For Gemini Cloud Models
# ============================================
GEMINI_API_KEY=your_gemini_api_key_here

# ============================================
# OPTIONAL: For PubMed Tool
# ============================================
# Free but requires email for NCBI compliance
PUBMED_EMAIL=your_email@example.com

# ============================================
# OPTIONAL: Neo4j Graph Database
# ============================================
# Only if you're running Neo4j locally
NEO4J_URI=bolt://localhost:7687
NEO4J_USERNAME=neo4j
NEO4J_PASSWORD=your_neo4j_password

# ============================================
# NOT NEEDED: These APIs Don't Require Keys
# ============================================
# ✅ DuckDuckGo (Web Search) - No key needed
# ✅ Wikipedia - No key needed
# ✅ arXiv - No key needed
# ✅ Stack Overflow - No key needed (uses public API)
# ✅ Calculator - Built-in Python, no API
```

---

## 🎯 **Which Tools Are Used By Each Role?**

| Role | Tools Available |
|------|----------------|
| 💬 **General Assistant** | Web Search, Wikipedia, Calculator |
| 🔬 **Research Expert** | Web Search, Wikipedia, PubMed, arXiv, Calculator |
| 👨‍🏫 **AI Tutor** | Web Search, Wikipedia, Calculator |
| 📊 **Data Analyst** | Web Search, Wikipedia, Calculator |
| 🎨 **Creative Writer** | Web Search, Wikipedia |
| ⚕️ **Healthcare Assistant** | PubMed, Wikipedia, Web Search, Calculator |
| 💻 **Code Assistant** | Stack Overflow, Web Search, Wikipedia, Calculator |
| ⚖️ **Legal Advisor** | Web Search, Wikipedia |
| 💼 **Business Consultant** | Web Search, Wikipedia, Calculator |
| 🎓 **Academic Researcher** | arXiv, PubMed, Web Search, Wikipedia, Stack Overflow, Calculator |

---

## 🧪 **Testing Tools**

### Test if tools work:

```bash
# Test Web Search (DuckDuckGo)
curl -X POST http://localhost:8000/api/query \
  -H "Content-Type: application/json" \
  -d '{
    "query": "What is the latest news about AI?",
    "model": "gemini-2.5-flash",
    "role": "general"
  }'

# Test PubMed (Healthcare)
curl -X POST http://localhost:8000/api/query \
  -H "Content-Type: application/json" \
  -d '{
    "query": "Recent research on diabetes treatment",
    "model": "gemini-2.5-flash",
    "role": "healthcare"
  }'

# Test Stack Overflow (Code)
curl -X POST http://localhost:8000/api/query \
  -H "Content-Type: application/json" \
  -d '{
    "query": "How to handle async errors in Python?",
    "model": "gemini-2.5-flash",
    "role": "code"
  }'
```

---

## 🚀 **How Tools Work**

1. **User asks a question** in a specific role (e.g., Healthcare Assistant)
2. **Agent Orchestrator** analyzes the query
3. **Selects appropriate tool** based on:
   - Query intent (medical → PubMed, coding → Stack Overflow)
   - Role capabilities (what tools the role has access to)
4. **Executes tool** and gets results
5. **LLM synthesizes** the tool output into a natural response
6. **User gets answer** with sources/context

---

## 💡 **Pro Tips**

### Minimum Setup (Just to Get Started):
```bash
# Only this is required:
GEMINI_API_KEY=your_key_here
```

### Recommended Setup (For All Features):
```bash
GEMINI_API_KEY=your_key_here
PUBMED_EMAIL=your_email@example.com  # For medical queries
```

### Full Setup (With Graph DB):
```bash
GEMINI_API_KEY=your_key_here
PUBMED_EMAIL=your_email@example.com
NEO4J_URI=bolt://localhost:7687
NEO4J_USERNAME=neo4j
NEO4J_PASSWORD=your_password
```

---

## ❓ **FAQ**

### Q: Do I need all these API keys?
**A:** No! Only `GEMINI_API_KEY` is required. All tools work without keys except PubMed (which just needs an email, not a key).

### Q: What happens if I don't add PUBMED_EMAIL?
**A:** The PubMed tool won't work, but all other tools will work fine. Healthcare Assistant will fall back to Web Search and Wikipedia.

### Q: Are these APIs free?
**A:** Yes! All tools use completely free APIs:
- **Gemini**: 1,500 requests/day free
- **DuckDuckGo**: Unlimited, free
- **Wikipedia**: Unlimited, free
- **PubMed**: Unlimited, free (just needs email)
- **arXiv**: Unlimited, free
- **Stack Overflow**: 300 requests/day free

### Q: How do I know if a tool is being used?
**A:** Check the backend logs! When a tool is used, you'll see:
```
INFO:     Tool called: web_search
INFO:     Tool result: Found 5 results
```

### Q: Can I add more tools?
**A:** Yes! Create a new tool in `/backend/tools/` following the `BaseTool` pattern. See existing tools for examples.

---

## 🎊 **You're Ready!**

**Minimum to start:**
```bash
# backend/.env
GEMINI_API_KEY=your_actual_key_here
```

**That's it!** All 6 tools will work (PubMed will just need email if you want to use it).

Happy querying! 🚀

