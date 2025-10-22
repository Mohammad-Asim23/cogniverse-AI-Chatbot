# 🚀 Cogniverse v2 - Implementation Plan

## 🎯 Vision
Transform Cogniverse from a conversational assistant into a **Context-Aware Intelligent Agent** with:
- Multi-domain expertise (10+ roles)
- Tool-calling capabilities (APIs, search, analysis)
- Graph reasoning (Neo4j)
- Persistent memory & chat history
- Agentic workflows

---

## 📊 v1.5 → v2.0 Upgrade Path

### ✅ Already Have (v1.5)
- Role-based personalities (5 roles)
- Dual model support (Gemma + Gemini)
- Memory system (SQLite)
- Vector RAG (ChromaDB)
- Modern UI with suggestions

### 🆕 Need to Add (v2.0)

#### **Core Features:**
1. ✅ **Chat Session Management**
   - Multiple chat threads
   - New chat on role/model switch
   - Chat history sidebar
   - Chat naming & search

2. ✅ **Expanded Roles (10 total)**
   - Healthcare Advisor
   - Code Assistant
   - Legal Advisor
   - Business Analyst
   - Academic Researcher
   - + existing 5 roles

3. ✅ **Tool System & Agentic Capabilities**
   - Function calling framework
   - Web search integration
   - API tool registry (PubMed, arXiv, etc.)
   - Python code execution (sandboxed)
   - Summarization tools

4. 🔄 **Graph Hybrid RAG**
   - Neo4j integration
   - Entity extraction from documents
   - Graph-based reasoning
   - Hybrid retrieval (vector + graph)

5. ✅ **Query Enhancement**
   - Query rewriting
   - Intent detection
   - Multi-source retrieval
   - Result re-ranking

6. ✅ **Enhanced Memory**
   - User domain preferences
   - Cross-session continuity
   - Personalized responses
   - Conversation summarization

7. ✅ **Response Transparency**
   - Show tools used
   - Display reasoning steps
   - Cite sources (docs + graph + APIs)
   - Confidence scoring

---

## 🏗️ Architecture Changes

### Current (v1.5):
```
User → Frontend → Backend API → EnhancedQueryService → LLM → Response
                              ↓
                        Memory + Vector DB
```

### Target (v2.0):
```
User → Frontend → Backend API → Agent Orchestrator
                                      ↓
                    ┌─────────────────┴──────────────────┐
                    ↓                 ↓                   ↓
              Query Router      Context Manager    Tool Registry
                    ↓                 ↓                   ↓
              ┌─────┴─────┐    ┌─────┴─────┐      ┌─────┴─────┐
              ↓           ↓    ↓           ↓      ↓           ↓
           Gemma      Gemini  Vector    Graph   Search      APIs
                              (Chroma)  (Neo4j)  (Web)   (PubMed,
                                                          arXiv, etc.)
                    ↓
              Response Builder → Frontend
```

---

## 📋 Implementation Phases

### **PHASE 1: Chat Session Management** (Day 1)
**Priority: HIGH** - User requested this first

**Backend:**
- [ ] Create `ChatSession` model (SQLAlchemy)
- [ ] Add `session_service.py` for CRUD operations
- [ ] API endpoints:
  - `POST /api/chats/new` - Create new chat
  - `GET /api/chats/list` - List all chats
  - `GET /api/chats/{id}` - Get chat messages
  - `PUT /api/chats/{id}` - Update chat name
  - `DELETE /api/chats/{id}` - Delete chat
  - `POST /api/chats/switch` - Switch chat on role/model change

**Frontend:**
- [ ] Add `ChatSidebar.vue` component
- [ ] Add "New Chat" button in header
- [ ] Auto-create chat on first message
- [ ] Auto-switch chat on role/model change
- [ ] Display chat list with timestamps
- [ ] Chat search/filter

**Files to Create:**
- `backend/database/models.py` (add ChatSession)
- `backend/services/session_service.py`
- `backend/services/chat_manager.py`
- `frontend/src/components/ChatSidebar.vue`

---

### **PHASE 2: Expanded Roles** (Day 1-2)

**New Roles to Add:**

1. **🏥 Healthcare Advisor**
   - Domain: Medical research, drugs, treatments
   - Tools: PubMed, FDA API, medical databases
   - Style: Evidence-based, cautious, cites studies

2. **💻 Code Assistant**
   - Domain: Programming, debugging, code review
   - Tools: GitHub, Stack Overflow, code execution
   - Style: Technical, practical, provides examples

3. **⚖️ Legal Advisor**
   - Domain: Legal research, case analysis
   - Tools: Legal databases, case law search
   - Style: Formal, precise, cites precedents

4. **💼 Business Analyst**
   - Domain: Market analysis, business insights
   - Tools: Financial APIs, news APIs
   - Style: Strategic, data-driven, actionable

5. **🎓 Academic Researcher**
   - Domain: Scientific research, papers
   - Tools: arXiv, Semantic Scholar, citations
   - Style: Rigorous, thorough, well-cited

**Backend Changes:**
- [ ] Update role configurations in `enhanced_query_service.py`
- [ ] Add tool mappings per role
- [ ] Create role-specific prompts

**Frontend Changes:**
- [ ] Update role selector with new roles
- [ ] Add role icons/descriptions
- [ ] Show available tools per role

**Files to Update:**
- `backend/services/enhanced_query_service.py`
- `backend/main.py` (update `/api/roles`)
- `frontend/src/App.vue`

---

### **PHASE 3: Tool System & Function Calling** (Day 2-3)

**Core Infrastructure:**
- [ ] Create `ToolRegistry` class
- [ ] Define `Tool` base class
- [ ] Implement function calling parser
- [ ] Add tool execution engine
- [ ] Error handling for tool failures

**Built-in Tools:**

1. **Web Search Tool**
   - DuckDuckGo (free, no API key)
   - Returns: Top 5 results with snippets

2. **PubMed Search Tool**
   - Medical/healthcare papers
   - Returns: Paper titles, abstracts, links

3. **arXiv Search Tool**
   - Research papers (CS, physics, math)
   - Returns: Paper metadata, abstracts, PDFs

4. **Stack Overflow Search Tool**
   - Code questions/answers
   - Returns: Top answers with code snippets

5. **Wikipedia Tool**
   - General knowledge lookup
   - Returns: Article summaries

6. **Calculator Tool**
   - Mathematical calculations
   - Returns: Computed results

7. **Summarization Tool**
   - Summarize long documents
   - Uses LLM for condensation

8. **Code Execution Tool** (Sandboxed)
   - Run Python code safely
   - Returns: Output or errors

**Files to Create:**
- `backend/tools/__init__.py`
- `backend/tools/base_tool.py`
- `backend/tools/tool_registry.py`
- `backend/tools/search_tools.py`
- `backend/tools/api_tools.py`
- `backend/tools/code_tools.py`
- `backend/services/agent_orchestrator.py`

---

### **PHASE 4: Query Enhancement** (Day 3-4)

**Query Rewriting:**
- [ ] Implement query rewriter using LLM
- [ ] Break complex queries into sub-queries
- [ ] Detect query intent (search, analyze, summarize)

**Intent Detection:**
- [ ] Create intent classifier
- [ ] Map intents to tools/actions
- [ ] Route queries appropriately

**Multi-Source Retrieval:**
- [ ] Parallel retrieval from multiple sources
- [ ] Result aggregation
- [ ] Deduplication

**Re-ranking:**
- [ ] Implement cross-encoder re-ranker
- [ ] Score relevance of retrieved chunks
- [ ] Sort by confidence

**Files to Create:**
- `backend/services/query_rewriter.py`
- `backend/services/intent_detector.py`
- `backend/services/retrieval_orchestrator.py`
- `backend/services/reranker.py`

---

### **PHASE 5: Graph Integration** (Day 4-5)

**Neo4j Setup:**
- [ ] Add Neo4j to docker-compose
- [ ] Create graph connection service
- [ ] Define entity/relationship schemas

**Entity Extraction:**
- [ ] Extract entities from documents using LLM
- [ ] Identify relationships
- [ ] Store in Neo4j

**Graph Reasoning:**
- [ ] Cypher query generation
- [ ] Graph traversal for related concepts
- [ ] Combine graph + vector results

**Hybrid Retrieval:**
- [ ] Vector search (semantic)
- [ ] Graph search (relationships)
- [ ] Keyword search (BM25)
- [ ] Merge and rank results

**Files to Create:**
- `backend/services/graph_service.py`
- `backend/services/entity_extractor.py`
- `backend/services/hybrid_retriever.py`
- `docker-compose.yml` (add Neo4j)

---

### **PHASE 6: Enhanced Memory & Personalization** (Day 5-6)

**User Profiles:**
- [ ] Store user domain preferences
- [ ] Track expertise level
- [ ] Remember interaction patterns

**Conversation Summarization:**
- [ ] Summarize long conversations
- [ ] Store semantic summaries as vectors
- [ ] Quick context retrieval

**Cross-Session Memory:**
- [ ] Link related conversations
- [ ] Maintain long-term context
- [ ] Personalized greetings/responses

**Files to Create:**
- `backend/services/profile_service.py`
- `backend/services/conversation_summarizer.py`
- `backend/database/models.py` (add UserProfile)

---

### **PHASE 7: Response Transparency Dashboard** (Day 6-7)

**Backend:**
- [ ] Track reasoning steps
- [ ] Log tool usage
- [ ] Record source attribution
- [ ] Calculate confidence scores

**Frontend:**
- [ ] Add "Reasoning Steps" section
- [ ] Show tools used (collapsible)
- [ ] Display sources (docs, graph, APIs)
- [ ] Visualize confidence

**Files to Create:**
- `backend/services/transparency_logger.py`
- `frontend/src/components/ReasoningPanel.vue`
- `frontend/src/components/ToolUsagePanel.vue`

---

### **PHASE 8: Frontend Enhancements** (Day 7)

**Chat Management UI:**
- [ ] Sidebar with chat history
- [ ] New chat button
- [ ] Chat renaming
- [ ] Chat search/filter
- [ ] Delete chat confirmation

**Role Selector Enhancement:**
- [ ] Show tools available per role
- [ ] Role descriptions with icons
- [ ] Quick role switching

**Response Display:**
- [ ] Expandable tool usage
- [ ] Source citations
- [ ] Graph visualizations
- [ ] Code syntax highlighting

**Settings:**
- [ ] User domain selection
- [ ] Expertise level
- [ ] Tool preferences
- [ ] Memory settings

---

## 🛠️ Tech Stack Updates

### New Dependencies:

**Backend:**
```python
# Add to requirements.txt
neo4j==5.14.0              # Graph database driver
langchain==0.1.0           # Agent framework (optional)
duckduckgo-search==4.1.0   # Free web search
biopython==1.81            # PubMed API
arxiv==2.1.0               # arXiv API
rank-bm25==0.2.2           # BM25 keyword search
sentence-transformers      # Already have (for reranking)
python-multipart           # Already have
redis==5.0.1               # Enhanced caching (optional)
```

**Frontend:**
```json
// Add to package.json
"recharts": "^2.10.0",      // Charts for analytics
"lucide-vue-next": "^0.292.0", // More icons
"@vueuse/core": "^10.7.0"   // Vue utilities
```

**Infrastructure:**
```yaml
# docker-compose.yml additions
- Neo4j (graph database)
- Redis (caching - optional)
```

---

## 📁 New File Structure

```
cogniverse-v2/
├── backend/
│   ├── services/
│   │   ├── agent_orchestrator.py       # NEW - Main agent controller
│   │   ├── session_service.py          # NEW - Chat management
│   │   ├── query_rewriter.py           # NEW - Query enhancement
│   │   ├── intent_detector.py          # NEW - Intent classification
│   │   ├── retrieval_orchestrator.py   # NEW - Multi-source retrieval
│   │   ├── reranker.py                 # NEW - Result reranking
│   │   ├── graph_service.py            # NEW - Neo4j operations
│   │   ├── entity_extractor.py         # NEW - NER for graph
│   │   ├── profile_service.py          # NEW - User profiles
│   │   ├── transparency_logger.py      # NEW - Reasoning tracking
│   │   └── enhanced_query_service.py   # UPDATED
│   ├── tools/                          # NEW - Tool system
│   │   ├── __init__.py
│   │   ├── base_tool.py
│   │   ├── tool_registry.py
│   │   ├── search_tools.py
│   │   ├── api_tools.py
│   │   ├── code_tools.py
│   │   └── summarization_tools.py
│   ├── agents/                         # NEW - Agent definitions
│   │   ├── __init__.py
│   │   ├── base_agent.py
│   │   ├── retriever_agent.py
│   │   ├── planner_agent.py
│   │   └── executor_agent.py
│   └── database/
│       └── models.py                   # UPDATED - Add ChatSession
├── frontend/
│   ├── src/
│   │   ├── components/
│   │   │   ├── ChatSidebar.vue         # NEW
│   │   │   ├── ReasoningPanel.vue      # NEW
│   │   │   ├── ToolUsagePanel.vue      # NEW
│   │   │   ├── GraphVisualization.vue  # NEW
│   │   │   └── ...existing components
│   │   ├── composables/                # NEW
│   │   │   ├── useChatManagement.js
│   │   │   └── useToolTracking.js
│   │   └── App.vue                     # UPDATED
└── docker-compose.yml                  # UPDATED - Add Neo4j
```

---

## 🚦 Decision Points

### **Question 1: APIs**
Which APIs should I integrate?
- [ ] All free APIs (PubMed, arXiv, DuckDuckGo, etc.)
- [ ] Include paid API support (Tavily, SerpAPI, etc.)
- [ ] User will provide API keys later

### **Question 2: Neo4j**
How to set up Neo4j?
- [ ] Docker Compose (local)
- [ ] Neo4j Aura (cloud free tier)
- [ ] Skip for now, add later

### **Question 3: Code Execution**
Enable Python code execution?
- [ ] Yes, sandboxed (using RestrictedPython)
- [ ] No, too risky
- [ ] Add later

### **Question 4: LangChain**
Use LangChain framework?
- [ ] Yes (faster agent development)
- [ ] No (custom implementation, more control)

---

## 📈 Implementation Timeline

**If starting now:**

| Day | Phase | Deliverable |
|-----|-------|-------------|
| 1 | Chat Management + Expanded Roles | Working chat sessions, 10 roles |
| 2 | Tool System Foundation | Tool registry, 3-4 basic tools |
| 3 | Query Enhancement + More Tools | Query rewriting, 8+ tools |
| 4 | Agent Orchestrator | Function calling, tool routing |
| 5 | Graph Integration | Neo4j setup, entity extraction |
| 6 | Memory Enhancement | User profiles, personalization |
| 7 | Frontend Polish | Dashboard, transparency, UX |

**Total: ~7 days for full v2.0**

---

## 🎯 MVP (Minimum Viable Product) for v2.0

If we want to ship faster, core features:
1. ✅ Chat session management (MUST HAVE)
2. ✅ 10 roles with descriptions
3. ✅ 5-6 essential tools (search, PubMed, arXiv, Wikipedia, calculator)
4. ✅ Function calling framework
5. ✅ Tool usage transparency
6. 🔄 Graph integration (OPTIONAL for MVP)

**MVP Timeline: ~3-4 days**

---

## 🚀 Let's Start!

**Ready to begin Phase 1?**
1. Chat session management
2. Role expansion
3. Tool system

**Please confirm:**
- Use only free APIs? ✅
- Docker Compose for Neo4j? ⏳
- Custom agents or LangChain? ⏳
- Start with MVP or full v2.0? ⏳

---

**Next Steps: Awaiting your decisions, then we build! 🔨**

