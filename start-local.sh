#!/bin/bash

# Cogniverse v1 - Complete Local Setup and Start Script

set -e  # Exit on error

echo "🧠 Cogniverse v1 - Complete Setup & Start"
echo "=========================================="
echo ""

# Colors
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
RED='\033[0;31m'
NC='\033[0m' # No Color

# Get the script directory
SCRIPT_DIR="$( cd "$( dirname "${BASH_SOURCE[0]}" )" && pwd )"
cd "$SCRIPT_DIR"

echo "📍 Working directory: $SCRIPT_DIR"
echo ""

# Step 1: Backend Setup
echo "🔧 Step 1: Setting up Backend..."
echo "--------------------------------"

cd backend

# Check if venv exists
if [ ! -d "venv" ]; then
    echo "Creating Python virtual environment..."
    python3 -m venv venv
fi

# Activate virtual environment
echo "Activating virtual environment..."
source venv/bin/activate

# Install/Upgrade pip
echo "Upgrading pip..."
pip install --upgrade pip --quiet

# Install dependencies
echo "Installing Python dependencies..."
echo "This may take a few minutes..."
pip install -r requirements.txt --quiet

if [ $? -ne 0 ]; then
    echo -e "${RED}❌ Failed to install Python dependencies${NC}"
    echo "Trying to install greenlet separately..."
    pip install greenlet==3.0.3
    pip install -r requirements.txt
fi

# Create necessary directories
echo "Creating storage directories..."
mkdir -p uploads vector_store

# Check for .env file
if [ ! -f ".env" ]; then
    echo "Creating .env file from template..."
    cp .env.example .env
    echo -e "${YELLOW}⚠️  Please edit backend/.env and add your GEMINI_API_KEY if needed${NC}"
fi

echo -e "${GREEN}✓ Backend setup complete${NC}"
echo ""

cd ..

# Step 2: Frontend Setup
echo "🎨 Step 2: Setting up Frontend..."
echo "--------------------------------"

cd frontend

# Check if node_modules exists
if [ ! -d "node_modules" ]; then
    echo "Installing Node.js dependencies..."
    echo "This may take a few minutes..."
    npm install
else
    echo "Node modules already installed"
fi

echo -e "${GREEN}✓ Frontend setup complete${NC}"
echo ""

cd ..

# Step 3: Check Ollama
echo "🤖 Step 3: Checking Ollama..."
echo "----------------------------"

if command -v ollama &> /dev/null; then
    echo "Ollama is installed"
    
    # Check if Ollama is running
    if curl -s http://localhost:11434/api/tags &> /dev/null; then
        echo "Ollama service is running"
        
        # Check if gemma3:4b is installed
        if ollama list | grep -q "gemma3:4b"; then
            echo -e "${GREEN}✓ Model gemma3:4b is available${NC}"
        else
            echo -e "${YELLOW}⚠️  Model gemma3:4b not found${NC}"
            echo "Pulling gemma3:4b model (this will take a few minutes)..."
            ollama pull gemma3:4b
        fi
    else
        echo -e "${YELLOW}⚠️  Ollama service not running${NC}"
        echo "Starting Ollama in background..."
        ollama serve &
        sleep 3
        
        # Check for model
        if ! ollama list | grep -q "gemma3:4b"; then
            echo "Pulling gemma3:4b model..."
            ollama pull gemma3:4b
        fi
    fi
else
    echo -e "${RED}❌ Ollama not installed${NC}"
    echo "Please install Ollama from: https://ollama.ai"
    echo "For now, you can use cloud models (Gemini) if you have an API key"
fi

echo ""

# Step 4: Start Services
echo "🚀 Step 4: Starting Services..."
echo "------------------------------"

# Create log directory
mkdir -p logs

# Start backend
echo "Starting Backend API..."
cd backend
source venv/bin/activate
python main.py > ../logs/backend.log 2>&1 &
BACKEND_PID=$!
echo "Backend started (PID: $BACKEND_PID)"
cd ..

# Wait for backend to start
echo "Waiting for backend to initialize..."
sleep 3

# Check if backend is running
if curl -s http://localhost:8000/health &> /dev/null; then
    echo -e "${GREEN}✓ Backend is running on http://localhost:8000${NC}"
else
    echo -e "${YELLOW}⚠️  Backend may still be starting...${NC}"
fi

# Start frontend
echo "Starting Frontend UI..."
cd frontend
npm run dev > ../logs/frontend.log 2>&1 &
FRONTEND_PID=$!
echo "Frontend started (PID: $FRONTEND_PID)"
cd ..

# Wait for frontend to start
echo "Waiting for frontend to initialize..."
sleep 3

# Save PIDs for cleanup
echo "$BACKEND_PID" > .backend.pid
echo "$FRONTEND_PID" > .frontend.pid

echo ""
echo "=========================================="
echo -e "${GREEN}✅ Cogniverse v1 is now running!${NC}"
echo "=========================================="
echo ""
echo "📍 Access Points:"
echo "   🎨 Frontend UI:    http://localhost:3000"
echo "   🔙 Backend API:    http://localhost:8000"
echo "   📚 API Docs:       http://localhost:8000/docs"
echo ""
echo "📊 Logs:"
echo "   Backend:  tail -f logs/backend.log"
echo "   Frontend: tail -f logs/frontend.log"
echo ""
echo "🛑 To stop all services:"
echo "   ./stop-local.sh"
echo ""
echo "💡 Tips:"
echo "   1. Upload a document via the UI"
echo "   2. Ask questions about your documents"
echo "   3. Switch models in Settings (⚙️)"
echo "   4. Check confidence scores for answers"
echo ""
echo "Press Ctrl+C to stop monitoring (services will continue running)"
echo ""

# Monitor services
trap "echo ''; echo 'Services still running. Use ./stop-local.sh to stop them.'; exit 0" INT

echo "Monitoring services... (Ctrl+C to exit)"
while true; do
    # Check backend
    if ! kill -0 $BACKEND_PID 2>/dev/null; then
        echo -e "${RED}❌ Backend stopped unexpectedly!${NC}"
        echo "Check logs/backend.log for errors"
        break
    fi
    
    # Check frontend
    if ! kill -0 $FRONTEND_PID 2>/dev/null; then
        echo -e "${RED}❌ Frontend stopped unexpectedly!${NC}"
        echo "Check logs/frontend.log for errors"
        break
    fi
    
    sleep 5
done

