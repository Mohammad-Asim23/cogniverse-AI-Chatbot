# 🔌 Cogniverse v1 - API Examples

This document provides examples of how to interact with the Cogniverse API.

## Base URL

- **Local Development**: `http://localhost:8000`
- **Docker**: `http://localhost:8000`

## Authentication

Currently, no authentication is required (v1). Future versions will include API keys and OAuth.

---

## 📚 Document Management

### Upload Document

Upload a document for processing and embedding.

**Request:**
```bash
curl -X POST "http://localhost:8000/api/documents/upload" \
  -H "Content-Type: multipart/form-data" \
  -F "file=@/path/to/document.pdf" \
  -F "category=research"
```

**Response:**
```json
{
  "filename": "document.pdf",
  "document_id": "a1b2c3d4-5e6f-7g8h-9i0j-k1l2m3n4o5p6",
  "chunks_created": 42,
  "status": "success"
}
```

### List Documents

Get all uploaded documents.

**Request:**
```bash
curl -X GET "http://localhost:8000/api/documents"
```

**Response:**
```json
{
  "documents": [
    {
      "document_id": "a1b2c3d4-5e6f-7g8h-9i0j-k1l2m3n4o5p6",
      "document_name": "document.pdf",
      "chunk_count": 42,
      "category": "research"
    }
  ]
}
```

### Delete Document

Remove a document and its embeddings.

**Request:**
```bash
curl -X DELETE "http://localhost:8000/api/documents/a1b2c3d4-5e6f-7g8h-9i0j-k1l2m3n4o5p6"
```

**Response:**
```json
{
  "status": "success",
  "message": "Document a1b2c3d4-5e6f-7g8h-9i0j-k1l2m3n4o5p6 deleted"
}
```

---

## 🤖 Query Processing

### Send Query (Regular)

Ask a question and get an answer with sources.

**Request:**
```bash
curl -X POST "http://localhost:8000/api/query" \
  -H "Content-Type: application/json" \
  -d '{
    "query": "What are the main findings of the research?",
    "model": "gemma3:4b",
    "user_id": "user123",
    "session_id": "session456"
  }'
```

**Response:**
```json
{
  "answer": "Based on the research documents, the main findings are:\n\n1. Finding one...\n2. Finding two...\n3. Finding three...",
  "sources": [
    {
      "document": "research_paper.pdf",
      "content": "The study revealed that...",
      "score": 0.87
    },
    {
      "document": "methodology.pdf",
      "content": "Our approach demonstrates...",
      "score": 0.82
    }
  ],
  "context_info": {
    "retrieved_chunks": 5,
    "model_used": "gemma3:4b",
    "has_memory": true
  },
  "confidence_score": 0.85
}
```

### Send Query (Streaming)

Get streaming response for real-time updates.

**Request:**
```bash
curl -X POST "http://localhost:8000/api/query/stream" \
  -H "Content-Type: application/json" \
  -d '{
    "query": "Summarize the document",
    "model": "gemma3:4b",
    "stream": true
  }'
```

**Response:**
```
data: Based
data:  on
data:  the
data:  document
data: ,
data:  the
data:  key
data:  points
data:  are
data: ...
```

---

## ⚙️ System Management

### Get Available Models

List all available LLM models.

**Request:**
```bash
curl -X GET "http://localhost:8000/api/models"
```

**Response:**
```json
[
  {
    "name": "gemma3:4b",
    "type": "local (Ollama)",
    "available": true
  },
  {
    "name": "gemini-pro",
    "type": "cloud (Gemini)",
    "available": true
  }
]
```

### Get System Statistics

Get statistics about the system.

**Request:**
```bash
curl -X GET "http://localhost:8000/api/stats"
```

**Response:**
```json
{
  "total_chunks": 284,
  "embedding_model": "sentence-transformers/all-MiniLM-L6-v2",
  "vector_db_type": "chroma"
}
```

### Clear Memory

Clear conversation history for a user session.

**Request:**
```bash
curl -X DELETE "http://localhost:8000/api/memory/user123/session456"
```

**Response:**
```json
{
  "status": "success",
  "message": "Memory cleared"
}
```

### Health Check

Check if the API is running.

**Request:**
```bash
curl -X GET "http://localhost:8000/health"
```

**Response:**
```json
{
  "status": "healthy"
}
```

---

## 🐍 Python Examples

### Using `requests` library

```python
import requests
import json

BASE_URL = "http://localhost:8000"

# Upload document
def upload_document(file_path):
    with open(file_path, 'rb') as f:
        files = {'file': f}
        response = requests.post(f"{BASE_URL}/api/documents/upload", files=files)
    return response.json()

# Query
def query(question, model="gemma3:4b"):
    data = {
        "query": question,
        "model": model,
        "user_id": "python_client",
        "session_id": "session_001"
    }
    response = requests.post(f"{BASE_URL}/api/query", json=data)
    return response.json()

# Usage
result = upload_document("document.pdf")
print(f"Uploaded: {result['filename']}, Chunks: {result['chunks_created']}")

answer = query("What is this document about?")
print(f"Answer: {answer['answer']}")
print(f"Confidence: {answer['confidence_score']}")
```

### Streaming with `requests`

```python
import requests
import json

def query_stream(question, model="gemma3:4b"):
    data = {
        "query": question,
        "model": model,
        "stream": True
    }
    
    with requests.post(
        f"{BASE_URL}/api/query/stream",
        json=data,
        stream=True
    ) as response:
        for line in response.iter_lines():
            if line:
                # Remove 'data: ' prefix
                text = line.decode('utf-8').replace('data: ', '')
                print(text, end='', flush=True)
        print()  # New line at end

# Usage
query_stream("Explain the methodology")
```

---

## 🟢 JavaScript/Node.js Examples

### Using `axios`

```javascript
const axios = require('axios');
const FormData = require('form-data');
const fs = require('fs');

const BASE_URL = 'http://localhost:8000';

// Upload document
async function uploadDocument(filePath) {
  const formData = new FormData();
  formData.append('file', fs.createReadStream(filePath));
  
  const response = await axios.post(
    `${BASE_URL}/api/documents/upload`,
    formData,
    {
      headers: formData.getHeaders()
    }
  );
  
  return response.data;
}

// Query
async function query(question, model = 'gemma3:4b') {
  const response = await axios.post(`${BASE_URL}/api/query`, {
    query: question,
    model: model,
    user_id: 'js_client',
    session_id: 'session_001'
  });
  
  return response.data;
}

// Usage
(async () => {
  const uploadResult = await uploadDocument('document.pdf');
  console.log(`Uploaded: ${uploadResult.filename}`);
  
  const answer = await query('What is this about?');
  console.log(`Answer: ${answer.answer}`);
  console.log(`Sources: ${answer.sources.length}`);
})();
```

### Fetch API (Browser)

```javascript
// Upload document
async function uploadDocument(file) {
  const formData = new FormData();
  formData.append('file', file);
  
  const response = await fetch('http://localhost:8000/api/documents/upload', {
    method: 'POST',
    body: formData
  });
  
  return await response.json();
}

// Query
async function query(question, model = 'gemma3:4b') {
  const response = await fetch('http://localhost:8000/api/query', {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json'
    },
    body: JSON.stringify({
      query: question,
      model: model,
      user_id: 'browser_client',
      session_id: 'session_001'
    })
  });
  
  return await response.json();
}

// Usage with file input
document.getElementById('fileInput').addEventListener('change', async (e) => {
  const file = e.target.files[0];
  const result = await uploadDocument(file);
  console.log('Uploaded:', result);
});

// Usage with query
const answer = await query('Summarize the main points');
console.log('Answer:', answer.answer);
```

---

## 🧪 Testing with Postman

### Import Collection

Create a new Postman collection with these endpoints:

1. **Upload Document**
   - Method: POST
   - URL: `{{base_url}}/api/documents/upload`
   - Body: form-data, key="file", type=File

2. **Query**
   - Method: POST
   - URL: `{{base_url}}/api/query`
   - Body: raw JSON
   ```json
   {
     "query": "Your question here",
     "model": "gemma3:4b"
   }
   ```

3. **List Documents**
   - Method: GET
   - URL: `{{base_url}}/api/documents`

4. **Get Models**
   - Method: GET
   - URL: `{{base_url}}/api/models`

### Environment Variables

Set `base_url` to `http://localhost:8000` in your Postman environment.

---

## 📝 Notes

### Error Handling

All endpoints return standard HTTP status codes:

- `200` - Success
- `400` - Bad Request (invalid input)
- `404` - Not Found
- `500` - Internal Server Error

Error response format:
```json
{
  "detail": "Error message describing what went wrong"
}
```

### Rate Limiting

Currently, no rate limiting is implemented in v1. Future versions will include:
- Per-user rate limits
- Per-endpoint rate limits
- Token bucket algorithm

### Model Selection

Choose the appropriate model based on your needs:

- **gemma3:4b** (local):
  - ✅ Fast response
  - ✅ Private (data never leaves your machine)
  - ✅ Works offline
  - ❌ Limited reasoning capability

- **gemini-pro** (cloud):
  - ✅ Powerful reasoning
  - ✅ Better accuracy
  - ✅ Latest knowledge
  - ❌ Requires internet
  - ❌ API costs

### Best Practices

1. **Chunk documents appropriately**: Default 500 chars works for most cases
2. **Use relevant file names**: Helps with source attribution
3. **Maintain session IDs**: For conversation continuity
4. **Handle streaming carefully**: Implement proper error handling
5. **Monitor confidence scores**: Low scores indicate uncertain answers

---

For more examples and integration guides, visit the [documentation](README.md).

