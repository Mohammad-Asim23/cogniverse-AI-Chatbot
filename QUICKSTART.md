# ⚡ Cogniverse v1 - Quick Start Guide

Get up and running with Cogniverse in 5 minutes!

## 🚀 Fastest Way to Start

### Using the Quick Start Script

```bash
cd cogniverse-v1
chmod +x run.sh
./run.sh
```

Follow the prompts to choose between:
1. **Local Development** - Best for development
2. **Docker** - Best for production-like setup

That's it! Visit http://localhost:3000 to start using Cogniverse.

---

## 📋 Prerequisites Checklist

Before starting, make sure you have:

- ✅ Python 3.11 or higher
- ✅ Node.js 20 or higher
- ✅ Ollama installed (for local models)
- ✅ 8GB RAM minimum (16GB recommended)
- ✅ 10GB free disk space

### Quick Checks

```bash
# Check Python
python3 --version  # Should be 3.11+

# Check Node
node --version  # Should be 20+

# Check Ollama
ollama --version  # Should be installed
```

---

## 🎯 5-Minute Setup

### Step 1: Install Ollama & Pull Model (2 minutes)

```bash
# macOS
brew install ollama

# Linux
curl -fsSL https://ollama.ai/install.sh | sh

# Windows: Download from https://ollama.ai

# Pull the model
ollama pull gemma3:4b
```

### Step 2: Start Backend (1 minute)

```bash
cd backend

# Create virtual environment
python3 -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Create .env
cp .env.example .env

# Start server
python main.py
```

Backend running at http://localhost:8000 ✓

### Step 3: Start Frontend (1 minute)

Open a new terminal:

```bash
cd frontend

# Install dependencies
npm install

# Start dev server
npm run dev
```

Frontend running at http://localhost:3000 ✓

### Step 4: Upload & Query (1 minute)

1. Open http://localhost:3000
2. Click "Choose File" and upload a PDF or TXT
3. Wait for processing (~10 seconds)
4. Ask a question: "What is this document about?"
5. Get your answer with sources! 🎉

---

## 🐳 Docker Quick Start (Alternative)

If you prefer Docker:

```bash
cd cogniverse-v1

# Copy environment file
cp backend/.env.example backend/.env

# Start everything
docker-compose up -d

# View logs
docker-compose logs -f

# Stop
docker-compose down
```

---

## 🎮 First Steps Tutorial

### 1. Upload a Document

**Try this sample PDF or create a simple text file:**

```text
# Create a test file
echo "Artificial Intelligence (AI) is transforming technology. 
Machine Learning is a subset of AI that enables systems to learn from data.
Deep Learning uses neural networks with multiple layers." > test.txt
```

Upload `test.txt` via the UI.

### 2. Ask Your First Question

Try these queries:

- "What is AI?"
- "Explain Machine Learning"
- "What are the differences between AI and Deep Learning?"

### 3. Check the Sources

Notice how each answer includes:
- **Source documents** used
- **Relevance scores** (0-1)
- **Confidence score** for the answer

### 4. Try Different Models

1. Click "Settings" (⚙️)
2. Switch between:
   - `gemma3:4b` (local, fast, private)
   - `gemini-pro` (cloud, powerful - requires API key)

### 5. Upload More Documents

Upload multiple related documents and ask questions that span across them!

---

## 🔑 Getting Gemini API Key (Optional)

For cloud-based models:

1. Visit https://makersuite.google.com/app/apikey
2. Sign in with Google
3. Click "Create API Key"
4. Copy the key
5. Add to `backend/.env`:
   ```env
   GEMINI_API_KEY=your_key_here
   ```
6. Restart backend

---

## 🎨 Customization

### Adjust Chunk Size

Edit `backend/.env`:

```env
CHUNK_SIZE=1000      # Larger chunks (more context)
CHUNK_OVERLAP=100    # More overlap (better continuity)
```

### Change Retrieval Settings

```env
TOP_K_DOCUMENTS=10        # Retrieve more documents
SIMILARITY_THRESHOLD=0.6  # Lower threshold (more permissive)
```

### Modify UI Theme

Edit `frontend/tailwind.config.js`:

```javascript
colors: {
  primary: {
    500: '#0ea5e9',  // Change to your color
    // ...
  }
}
```

---

## 📊 Sample Workflows

### Research Assistant

```
1. Upload research papers (PDFs)
2. Ask: "What are the main research questions?"
3. Ask: "What methodology was used?"
4. Ask: "What are the key findings?"
5. Ask: "What are the limitations?"
```

### Document Comparison

```
1. Upload version1.pdf and version2.pdf
2. Ask: "What are the differences between the documents?"
3. Ask: "What was added in version 2?"
4. Ask: "Compare the conclusions"
```

### Knowledge Base Q&A

```
1. Upload company SOPs, manuals, policies
2. Ask: "What is our return policy?"
3. Ask: "How do I reset a password?"
4. Ask: "What are the safety procedures?"
```

---

## 🐛 Common Issues

### "Connection refused" to backend

```bash
# Check if backend is running
curl http://localhost:8000/health

# Restart backend
cd backend
python main.py
```

### "Ollama not found"

```bash
# Check Ollama status
ollama list

# Restart Ollama
ollama serve
```

### "Module not found" errors

```bash
# Backend
cd backend
pip install -r requirements.txt

# Frontend
cd frontend
rm -rf node_modules
npm install
```

### Documents not being found

```bash
# Clear vector store and re-upload
rm -rf backend/vector_store
# Restart backend, then re-upload documents
```

---

## 📈 What's Next?

After getting started:

1. **Read the full [README.md](README.md)** for detailed features
2. **Check [API_EXAMPLES.md](API_EXAMPLES.md)** for programmatic access
3. **Review [ARCHITECTURE.md](ARCHITECTURE.md)** to understand the system
4. **See [SETUP.md](SETUP.md)** for advanced configuration

---

## 💡 Pro Tips

1. **Use descriptive file names** - Helps with source attribution
2. **Upload related documents together** - Better cross-document queries
3. **Start with specific questions** - More accurate answers
4. **Check confidence scores** - Low scores = uncertain answers
5. **Use local models for sensitive data** - Privacy-first approach

---

## 🆘 Need Help?

- **Issues**: Open a GitHub issue
- **Questions**: Check the [FAQ](#) (coming soon)
- **Documentation**: See [README.md](README.md)

---

**You're all set! Enjoy using Cogniverse v1! 🧠✨**

