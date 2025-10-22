#!/bin/bash

echo "🚀 COGNIVERSE v3.0 - FULL MVP STARTUP"
echo "======================================"
echo ""

# Colors
GREEN='\033[0;32m'
BLUE='\033[0;34m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

PROJECT_DIR="/Users/mac/dev/AI/Advanced GenAI/cogniverse-v1"

# Function to check if port is in use
check_port() {
    lsof -i:$1 >/dev/null 2>&1
    return $?
}

echo -e "${BLUE}📋 Pre-flight checks...${NC}"
echo ""

# Check Python
if ! command -v python &> /dev/null; then
    echo "❌ Python not found. Please install Python 3.10+"
    exit 1
fi
echo "✅ Python installed: $(python --version)"

# Check Node/npm
if ! command -v node &> /dev/null; then
    echo "❌ Node.js not found. Please install Node.js 16+"
    exit 1
fi
echo "✅ Node.js installed: $(node --version)"

# Check if ports are available
if check_port 8000; then
    echo "⚠️  Port 8000 is in use (backend)"
    echo "   Kill existing process? (y/n)"
    read -r response
    if [[ "$response" == "y" ]]; then
        lsof -ti:8000 | xargs kill -9 2>/dev/null
        echo "✅ Port 8000 freed"
    fi
fi

if check_port 5173; then
    echo "⚠️  Port 5173 is in use (frontend)"
    echo "   Kill existing process? (y/n)"
    read -r response
    if [[ "$response" == "y" ]]; then
        lsof -ti:5173 | xargs kill -9 2>/dev/null
        echo "✅ Port 5173 freed"
    fi
fi

echo ""
echo -e "${BLUE}📦 Step 1: Installing Backend Dependencies...${NC}"
cd "$PROJECT_DIR/backend"

if [ ! -d "venv" ]; then
    echo "Creating virtual environment..."
    python -m venv venv
fi

source venv/bin/activate

echo "Installing core packages..."
pip install --quiet "passlib[bcrypt]" "python-jose[cryptography]" bcrypt rank-bm25 pdfplumber Pillow 2>/dev/null

echo "✅ Backend dependencies installed"
echo ""

echo -e "${BLUE}📦 Step 2: Installing Frontend Dependencies...${NC}"
cd "$PROJECT_DIR/frontend"

if [ ! -d "node_modules" ]; then
    echo "Installing npm packages..."
    npm install --silent
fi

echo "Installing auth packages..."
npm install --silent vue-router@4 pinia 2>/dev/null

echo "✅ Frontend dependencies installed"
echo ""

echo -e "${BLUE}🔧 Step 3: Checking Configuration...${NC}"
cd "$PROJECT_DIR"

if [ ! -f ".env" ]; then
    echo "⚠️  No .env file found. Creating from template..."
    cp CONFIG_TEMPLATE.env .env
    echo ""
    echo "⚠️  IMPORTANT: Please add your Gemini API key to .env"
    echo "   Get it from: https://makersuite.google.com/app/apikey"
    echo ""
    echo "Press Enter to continue (or Ctrl+C to exit and configure)..."
    read
fi

echo "✅ Configuration ready"
echo ""

echo -e "${BLUE}🗄️  Step 4: Database Setup...${NC}"
cd "$PROJECT_DIR/backend"

if [ -f "cogniverse.db" ]; then
    echo "Database exists. Reset? (y/n)"
    read -r response
    if [[ "$response" == "y" ]]; then
        source venv/bin/activate
        python reset_db.py
    fi
else
    echo "Database will be created on first run"
fi

echo "✅ Database ready"
echo ""

echo -e "${GREEN}🚀 Starting Services...${NC}"
echo ""

# Start Backend
echo -e "${BLUE}Starting Backend on http://localhost:8000...${NC}"
cd "$PROJECT_DIR/backend"
source venv/bin/activate
python main.py > ../logs/backend.log 2>&1 &
BACKEND_PID=$!
echo "Backend PID: $BACKEND_PID"

# Wait for backend to start
echo "Waiting for backend to initialize..."
sleep 5

# Check if backend is running
if check_port 8000; then
    echo "✅ Backend is running!"
    echo "   📖 API Docs: http://localhost:8000/docs"
else
    echo "❌ Backend failed to start. Check logs/backend.log"
    exit 1
fi

echo ""

# Start Frontend
echo -e "${BLUE}Starting Frontend on http://localhost:5173...${NC}"
cd "$PROJECT_DIR/frontend"
npm run dev > ../logs/frontend.log 2>&1 &
FRONTEND_PID=$!
echo "Frontend PID: $FRONTEND_PID"

# Wait for frontend to start
echo "Waiting for frontend to initialize..."
sleep 3

# Check if frontend is running
if check_port 5173; then
    echo "✅ Frontend is running!"
    echo "   🌐 Web UI: http://localhost:5173"
else
    echo "❌ Frontend failed to start. Check logs/frontend.log"
    kill $BACKEND_PID 2>/dev/null
    exit 1
fi

echo ""
echo -e "${GREEN}✨ ============================================= ✨${NC}"
echo -e "${GREEN}🎉 COGNIVERSE v3.0 IS NOW RUNNING! 🎉${NC}"
echo -e "${GREEN}✨ ============================================= ✨${NC}"
echo ""
echo -e "${YELLOW}🌐 Open your browser:${NC}"
echo "   Frontend: http://localhost:5173"
echo "   Backend API: http://localhost:8000"
echo "   API Docs: http://localhost:8000/docs"
echo ""
echo -e "${YELLOW}📝 Next Steps:${NC}"
echo "   1. Register a new account"
echo "   2. Select a role (10 available)"
echo "   3. Start chatting with your AI assistant!"
echo ""
echo -e "${YELLOW}🛑 To stop all services:${NC}"
echo "   kill $BACKEND_PID $FRONTEND_PID"
echo "   or press Ctrl+C and run: ./stop-local.sh"
echo ""
echo -e "${YELLOW}📋 View Logs:${NC}"
echo "   Backend: tail -f logs/backend.log"
echo "   Frontend: tail -f logs/frontend.log"
echo ""
echo "Happy chatting! 🚀🧠✨"
echo ""

# Save PIDs for later
echo $BACKEND_PID > .backend.pid
echo $FRONTEND_PID > .frontend.pid

# Keep script running
wait

