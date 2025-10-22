#!/bin/bash

# Cogniverse v1 - Quick Start Script

echo "🧠 Cogniverse v1 - Starting..."

# Check if running in project root
if [ ! -f "docker-compose.yml" ]; then
    echo "❌ Error: Please run this script from the project root directory"
    exit 1
fi

# Function to check if command exists
command_exists() {
    command -v "$1" >/dev/null 2>&1
}

# Check prerequisites
echo "📋 Checking prerequisites..."

if ! command_exists python3; then
    echo "❌ Python 3 is not installed"
    exit 1
fi

if ! command_exists node; then
    echo "❌ Node.js is not installed"
    exit 1
fi

if ! command_exists ollama; then
    echo "⚠️  Ollama is not installed. Local models won't work."
    echo "   Install from: https://ollama.ai"
fi

echo "✅ Prerequisites checked"

# Check if .env exists
if [ ! -f "backend/.env" ]; then
    echo "📝 Creating .env file..."
    cp backend/.env.example backend/.env
    echo "⚠️  Please edit backend/.env and add your GEMINI_API_KEY if needed"
fi

# Ask user which mode to run
echo ""
echo "Select running mode:"
echo "1) Local Development (recommended for development)"
echo "2) Docker (recommended for production)"
read -p "Enter choice [1-2]: " choice

case $choice in
    1)
        echo ""
        echo "🚀 Starting in Local Development mode..."
        
        # Start Ollama if not running
        if command_exists ollama; then
            if ! curl -s http://localhost:11434/api/tags >/dev/null 2>&1; then
                echo "Starting Ollama..."
                ollama serve &
                sleep 2
            fi
            
            # Check if gemma3:4b is installed
            if ! ollama list | grep -q "gemma3:4b"; then
                echo "📥 Pulling gemma3:4b model (this may take a few minutes)..."
                ollama pull gemma3:4b
            fi
        fi
        
        # Start backend
        echo "Starting backend..."
        cd backend
        
        # Create venv if it doesn't exist
        if [ ! -d "venv" ]; then
            echo "Creating virtual environment..."
            python3 -m venv venv
        fi
        
        # Activate venv and install dependencies
        source venv/bin/activate
        pip install -q -r requirements.txt
        
        # Create directories
        mkdir -p uploads vector_store
        
        # Start backend in background
        python main.py &
        BACKEND_PID=$!
        cd ..
        
        echo "Backend started (PID: $BACKEND_PID)"
        
        # Start frontend
        echo "Starting frontend..."
        cd frontend
        
        # Install dependencies if needed
        if [ ! -d "node_modules" ]; then
            echo "Installing frontend dependencies..."
            npm install
        fi
        
        # Start frontend in background
        npm run dev &
        FRONTEND_PID=$!
        cd ..
        
        echo "Frontend started (PID: $FRONTEND_PID)"
        
        echo ""
        echo "✅ Cogniverse v1 is running!"
        echo ""
        echo "📍 Frontend: http://localhost:3000"
        echo "📍 Backend API: http://localhost:8000"
        echo "📍 API Docs: http://localhost:8000/docs"
        echo ""
        echo "Press Ctrl+C to stop all services"
        
        # Wait for Ctrl+C
        trap "echo ''; echo 'Stopping services...'; kill $BACKEND_PID $FRONTEND_PID 2>/dev/null; exit" INT
        wait
        ;;
        
    2)
        echo ""
        echo "🐳 Starting with Docker..."
        
        if ! command_exists docker; then
            echo "❌ Docker is not installed"
            exit 1
        fi
        
        if ! command_exists docker-compose; then
            echo "❌ Docker Compose is not installed"
            exit 1
        fi
        
        docker-compose up -d
        
        echo ""
        echo "✅ Cogniverse v1 is running in Docker!"
        echo ""
        echo "📍 Frontend: http://localhost:3000"
        echo "📍 Backend API: http://localhost:8000"
        echo "📍 API Docs: http://localhost:8000/docs"
        echo ""
        echo "To view logs: docker-compose logs -f"
        echo "To stop: docker-compose down"
        ;;
        
    *)
        echo "❌ Invalid choice"
        exit 1
        ;;
esac

