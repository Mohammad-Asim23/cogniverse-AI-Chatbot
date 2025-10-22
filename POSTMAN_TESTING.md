# 🧪 Cogniverse API - Postman Testing Guide

## 📍 Base URL

```
http://localhost:8000
```

---

## 1️⃣ Health Check

### GET /health

**Purpose:** Verify the API is running

**Request:**
```
GET http://localhost:8000/health
```

**Expected Response:**
```json
{
  "status": "healthy"
}
```

---

## 2️⃣ Get Available Models

### GET /api/models

**Purpose:** See which models are available

**Request:**
```
GET http://localhost:8000/api/models
```

**Expected Response:**
```json
[
  {
    "name": "gemma3:4b",
    "type": "local (Ollama)",
    "available": true
  },
  {
    "name": "gemini-2.5-flash",
    "type": "cloud (Gemini 2.5 Flash)",
    "available": true
  },
  {
    "name": "gemini-2.5-pro",
    "type": "cloud (Gemini 2.5 Pro)",
    "available": true
  }
]
```

**✅ If you see "gemini-2.5-flash" and "gemini-2.5-pro", the backend is updated correctly!**

---

## 3️⃣ Upload Document

### POST /api/documents/upload

**Purpose:** Upload a PDF, TXT, or DOCX file

**Request:**
- **Method:** POST
- **URL:** `http://localhost:8000/api/documents/upload`
- **Body Type:** form-data
- **Form Data:**
  - Key: `file` (type: File)
  - Value: Select your file

**cURL Example:**
```bash
curl -X POST http://localhost:8000/api/documents/upload \
  -F "file=@/path/to/your/document.pdf"
```

**Expected Response:**
```json
{
  "filename": "document.pdf",
  "document_id": "a1b2c3d4-5e6f-7g8h-9i0j-k1l2m3n4o5p6",
  "chunks_created": 15,
  "status": "success"
}
```

---

## 4️⃣ Send Query (Non-Streaming)

### POST /api/query

**Purpose:** Ask a question and get an answer

**Request:**
- **Method:** POST
- **URL:** `http://localhost:8000/api/query`
- **Headers:**
  - `Content-Type: application/json`
- **Body (JSON):**

```json
{
  "query": "What is this document about?",
  "model": "gemini-2.5-flash",
  "user_id": "test_user",
  "session_id": "test_session"
}
```

**Test with Gemma (local):**
```json
{
  "query": "What is this document about?",
  "model": "gemma3:4b",
  "user_id": "test_user",
  "session_id": "test_session"
}
```

**Test with Gemini Pro:**
```json
{
  "query": "What is this document about?",
  "model": "gemini-2.5-pro",
  "user_id": "test_user",
  "session_id": "test_session"
}
```

**cURL Example:**
```bash
curl -X POST http://localhost:8000/api/query \
  -H "Content-Type: application/json" \
  -d '{
    "query": "What is this document about?",
    "model": "gemini-2.5-flash",
    "user_id": "test_user",
    "session_id": "test_session"
  }'
```

**Expected Response:**
```json
{
  "answer": "Based on the document, this appears to be about...",
  "sources": [
    {
      "document": "document.pdf",
      "content": "Relevant text from the document...",
      "score": 0.85
    }
  ],
  "context_info": {
    "retrieved_chunks": 5,
    "model_used": "gemini-2.5-flash",
    "has_memory": false
  },
  "confidence_score": 0.85
}
```

---

## 5️⃣ List Documents

### GET /api/documents

**Purpose:** Get all uploaded documents

**Request:**
```
GET http://localhost:8000/api/documents
```

**Expected Response:**
```json
{
  "documents": [
    {
      "document_id": "abc123",
      "document_name": "document.pdf",
      "chunk_count": 15,
      "category": "unknown"
    }
  ]
}
```

---

## 6️⃣ Get System Stats

### GET /api/stats

**Purpose:** Get system statistics

**Request:**
```
GET http://localhost:8000/api/stats
```

**Expected Response:**
```json
{
  "total_chunks": 15,
  "embedding_model": "sentence-transformers/all-MiniLM-L6-v2",
  "vector_db_type": "chroma"
}
```

---

## 7️⃣ Delete Document

### DELETE /api/documents/{document_id}

**Purpose:** Remove a document

**Request:**
```
DELETE http://localhost:8000/api/documents/abc123
```

**Expected Response:**
```json
{
  "status": "success",
  "message": "Document abc123 deleted"
}
```

---

## 🧪 Postman Collection Setup

### Step 1: Create Collection

1. Open Postman
2. Click "New" → "Collection"
3. Name it "Cogniverse API"

### Step 2: Add Requests

For each API above, create a new request:

1. Click "Add Request"
2. Set method (GET/POST/DELETE)
3. Enter URL
4. Add headers/body as specified
5. Click "Save"

### Step 3: Create Environment

1. Click "Environments" (left sidebar)
2. Click "Create Environment"
3. Name it "Cogniverse Local"
4. Add variables:
   - `base_url`: `http://localhost:8000`
   - `user_id`: `test_user`
   - `session_id`: `test_session`

Then in requests, use `{{base_url}}` instead of full URL.

---

## 🔍 Troubleshooting Tests

### Test 1: Verify Backend is Running
```bash
curl http://localhost:8000/health
```
**Expected:** `{"status":"healthy"}`

### Test 2: Check Available Models
```bash
curl http://localhost:8000/api/models
```
**Expected:** Should show "gemini-2.5-flash" and "gemini-2.5-pro"

**❌ If you see "gemini-1.5-flash" or "gemini-pro", the backend has NOT been restarted!**

### Test 3: Simple Gemini Test
```bash
curl -X POST http://localhost:8000/api/query \
  -H "Content-Type: application/json" \
  -d '{
    "query": "Say hello in one word",
    "model": "gemini-2.5-flash",
    "user_id": "test",
    "session_id": "test"
  }'
```

**Expected:** Should return with an answer, not a 404 error

---

## 📊 Complete Test Sequence

### 1. Check Health
```bash
curl http://localhost:8000/health
```

### 2. Check Models (IMPORTANT!)
```bash
curl http://localhost:8000/api/models | jq
```
Look for "gemini-2.5-flash" in the output

### 3. Upload Document
```bash
curl -X POST http://localhost:8000/api/documents/upload \
  -F "file=@test.txt"
```

### 4. Test Query with Gemma
```bash
curl -X POST http://localhost:8000/api/query \
  -H "Content-Type: application/json" \
  -d '{
    "query": "What is this about?",
    "model": "gemma3:4b",
    "user_id": "test",
    "session_id": "test"
  }' | jq
```

### 5. Test Query with Gemini
```bash
curl -X POST http://localhost:8000/api/query \
  -H "Content-Type: application/json" \
  -d '{
    "query": "What is this about?",
    "model": "gemini-2.5-flash",
    "user_id": "test",
    "session_id": "test"
  }' | jq
```

---

## 🚨 Common Issues

### Issue 1: Still seeing 404 errors for Gemini

**Cause:** Backend not restarted with new code

**Fix:**
```bash
# Kill backend
lsof -ti:8000 | xargs kill -9

# Restart
cd backend
python main.py
```

### Issue 2: "Gemini-pro" still appears in models list

**Cause:** Backend running old code

**Fix:** Force restart and check file saved:
```bash
# Check if file was saved
cat backend/services/llm_service.py | grep "gemini-2.5"

# Should show: "gemini-2.5-flash" and "gemini-2.5-pro"
```

### Issue 3: Frontend showing old models

**Cause:** Browser cache

**Fix:**
1. Hard refresh: Cmd+Shift+R (Mac) or Ctrl+Shift+R (Windows)
2. Clear browser cache
3. Close and reopen browser

---

## ✅ Success Indicators

1. `/api/models` returns "gemini-2.5-flash"
2. Query with gemma3:4b works
3. Query with gemini-2.5-flash works
4. No 404 errors about model names

---

## 📝 Quick Copy-Paste Tests

**Test 1 - Health:**
```bash
curl http://localhost:8000/health
```

**Test 2 - Models:**
```bash
curl http://localhost:8000/api/models
```

**Test 3 - Simple Query (after uploading doc):**
```bash
curl -X POST http://localhost:8000/api/query \
  -H "Content-Type: application/json" \
  -d '{"query":"hello","model":"gemini-2.5-flash","user_id":"test","session_id":"test"}'
```

---

Need help? Check the response from `/api/models` first!

