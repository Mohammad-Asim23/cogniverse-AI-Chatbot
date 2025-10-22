#!/bin/bash

echo "🚀 Cogniverse v3.0 MVP - Complete Installation & Setup"
echo "======================================================"
echo ""

# Navigate to backend
cd "/Users/mac/dev/AI/Advanced GenAI/cogniverse-v1/backend"

echo "📦 Step 1: Installing all dependencies..."
echo "This may take a few minutes..."
echo ""

# Core dependencies (required)
pip install --quiet \
    "passlib[bcrypt]" \
    "python-jose[cryptography]" \
    bcrypt \
    rank-bm25 \
    pdfplumber \
    Pillow

echo "✅ Core dependencies installed"
echo ""

# Optional dependencies (nice to have)
echo "📦 Step 2: Installing optional dependencies..."
pip install --quiet \
    transformers \
    pdf2image \
    python-magic \
    loguru \
    pandas \
    plotly \
    || echo "⚠️  Some optional packages failed (not critical)"

echo ""
echo "✅ Optional dependencies installed"
echo ""

# Check for .env file
if [ ! -f .env ]; then
    echo "🔐 Step 3: Generating security keys..."
    
    SECRET_KEY=$(openssl rand -hex 32)
    JWT_KEY=$(openssl rand -hex 32)
    
    cat > .env << EOF
# Authentication (Required)
SECRET_KEY=$SECRET_KEY
JWT_SECRET_KEY=$JWT_KEY
JWT_ACCESS_TOKEN_EXPIRE_MINUTES=30
JWT_REFRESH_TOKEN_EXPIRE_DAYS=7
PASSWORD_MIN_LENGTH=8

# LLM (Add your API key)
GEMINI_API_KEY=your_gemini_api_key_here

# Neo4j (if using)
NEO4J_URI=bolt://localhost:7687
NEO4J_USERNAME=neo4j
NEO4J_PASSWORD=password

# Optional APIs
PUBMED_EMAIL=your_email@example.com
EOF
    
    echo "✅ Created .env file with security keys"
    echo "⚠️  IMPORTANT: Edit .env and add your GEMINI_API_KEY"
    echo ""
else
    echo "✅ .env file already exists"
    echo ""
fi

# Reset database
echo "🗄️  Step 4: Setting up database..."
python reset_db.py || echo "⚠️  Database reset may have issues, but continuing..."
echo ""

# Start the backend
echo "🎉 Installation complete!"
echo ""
echo "======================================================"
echo "🚀 Starting Cogniverse v3.0 API..."
echo "======================================================"
echo ""
echo "📖 API Documentation: http://localhost:8000/docs"
echo "🔐 First, register a user at: POST /api/auth/register"
echo ""
echo "Press Ctrl+C to stop the server"
echo ""

python main.py

