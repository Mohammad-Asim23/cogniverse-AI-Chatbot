#!/bin/bash

# Cogniverse v1 - System Verification Script

echo "🔍 Cogniverse v1 - System Verification"
echo "======================================"
echo ""

# Colors
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

success_count=0
warning_count=0
error_count=0

# Function to check command existence
check_command() {
    if command -v "$1" &> /dev/null; then
        echo -e "${GREEN}✓${NC} $2 installed: $(command -v $1)"
        ((success_count++))
        return 0
    else
        echo -e "${RED}✗${NC} $2 not found"
        ((error_count++))
        return 1
    fi
}

# Function to check service
check_service() {
    if curl -s "$1" &> /dev/null; then
        echo -e "${GREEN}✓${NC} $2 is running: $1"
        ((success_count++))
        return 0
    else
        echo -e "${YELLOW}⚠${NC} $2 not responding: $1"
        ((warning_count++))
        return 1
    fi
}

echo "📋 Checking Prerequisites..."
echo "----------------------------"

# Check Python
if check_command python3 "Python 3"; then
    version=$(python3 --version | grep -oE '[0-9]+\.[0-9]+')
    if [ "$(echo "$version >= 3.11" | bc)" -eq 1 ]; then
        echo -e "   ${GREEN}Version OK: $version${NC}"
    else
        echo -e "   ${YELLOW}Warning: Version $version (need 3.11+)${NC}"
        ((warning_count++))
    fi
fi

# Check Node
if check_command node "Node.js"; then
    version=$(node --version | grep -oE '[0-9]+' | head -1)
    if [ "$version" -ge 20 ]; then
        echo -e "   ${GREEN}Version OK: $(node --version)${NC}"
    else
        echo -e "   ${YELLOW}Warning: Version $(node --version) (need 20+)${NC}"
        ((warning_count++))
    fi
fi

# Check npm
check_command npm "npm"

# Check Ollama
check_command ollama "Ollama"

# Check Docker (optional)
if check_command docker "Docker"; then
    echo -e "   ${GREEN}Optional: Docker available${NC}"
else
    echo -e "   ${YELLOW}Optional: Docker not required but recommended${NC}"
fi

echo ""
echo "🔌 Checking Services..."
echo "----------------------"

# Check Backend
if check_service "http://localhost:8000/health" "Backend API"; then
    # Get stats
    stats=$(curl -s "http://localhost:8000/api/stats" 2>/dev/null)
    if [ ! -z "$stats" ]; then
        echo -e "   ${GREEN}API is responding${NC}"
    fi
else
    echo -e "   ${YELLOW}Tip: Start with 'cd backend && python main.py'${NC}"
fi

# Check Frontend
if check_service "http://localhost:3000" "Frontend UI"; then
    echo -e "   ${GREEN}UI is accessible${NC}"
else
    echo -e "   ${YELLOW}Tip: Start with 'cd frontend && npm run dev'${NC}"
fi

# Check Ollama Service
if check_service "http://localhost:11434/api/tags" "Ollama Service"; then
    # Check if model is installed
    if ollama list | grep -q "gemma3:4b"; then
        echo -e "   ${GREEN}Model gemma3:4b is installed${NC}"
        ((success_count++))
    else
        echo -e "   ${YELLOW}Model gemma3:4b not found${NC}"
        echo -e "   ${YELLOW}Tip: Run 'ollama pull gemma3:4b'${NC}"
        ((warning_count++))
    fi
else
    echo -e "   ${YELLOW}Tip: Start with 'ollama serve'${NC}"
fi

echo ""
echo "📁 Checking Files..."
echo "-------------------"

# Check key files
files=(
    "backend/main.py:Backend main file"
    "backend/requirements.txt:Backend dependencies"
    "backend/config.py:Backend configuration"
    "frontend/package.json:Frontend dependencies"
    "frontend/src/App.vue:Frontend main component"
    "docker-compose.yml:Docker configuration"
    "README.md:Documentation"
)

for item in "${files[@]}"; do
    IFS=':' read -r file desc <<< "$item"
    if [ -f "$file" ]; then
        echo -e "${GREEN}✓${NC} $desc: $file"
        ((success_count++))
    else
        echo -e "${RED}✗${NC} $desc missing: $file"
        ((error_count++))
    fi
done

echo ""
echo "🔧 Checking Configuration..."
echo "---------------------------"

# Check .env file
if [ -f "backend/.env" ]; then
    echo -e "${GREEN}✓${NC} Environment file exists: backend/.env"
    ((success_count++))
    
    # Check for API key
    if grep -q "GEMINI_API_KEY=your_" "backend/.env"; then
        echo -e "   ${YELLOW}⚠${NC} GEMINI_API_KEY not configured (optional)"
        ((warning_count++))
    elif grep -q "GEMINI_API_KEY=" "backend/.env"; then
        echo -e "   ${GREEN}GEMINI_API_KEY is configured${NC}"
    fi
else
    echo -e "${YELLOW}⚠${NC} Environment file missing: backend/.env"
    echo -e "   ${YELLOW}Tip: Run 'cp backend/.env.example backend/.env'${NC}"
    ((warning_count++))
fi

# Check if directories exist
dirs=("backend/uploads" "backend/vector_store")
for dir in "${dirs[@]}"; do
    if [ -d "$dir" ]; then
        echo -e "${GREEN}✓${NC} Directory exists: $dir"
        ((success_count++))
    else
        echo -e "${YELLOW}⚠${NC} Directory will be created: $dir"
        ((warning_count++))
    fi
done

echo ""
echo "📊 Summary"
echo "=========="
echo -e "${GREEN}✓ Successes: $success_count${NC}"
echo -e "${YELLOW}⚠ Warnings:  $warning_count${NC}"
echo -e "${RED}✗ Errors:    $error_count${NC}"
echo ""

# Overall status
if [ $error_count -eq 0 ] && [ $warning_count -eq 0 ]; then
    echo -e "${GREEN}🎉 All checks passed! System is ready.${NC}"
    echo ""
    echo "Start using Cogniverse:"
    echo "  Frontend: http://localhost:3000"
    echo "  Backend:  http://localhost:8000"
    echo "  API Docs: http://localhost:8000/docs"
    exit 0
elif [ $error_count -eq 0 ]; then
    echo -e "${YELLOW}⚠ System is mostly ready with some warnings.${NC}"
    echo ""
    echo "You can start using Cogniverse, but review the warnings above."
    exit 0
else
    echo -e "${RED}❌ System has errors that need to be fixed.${NC}"
    echo ""
    echo "Please resolve the errors above before starting."
    echo "See SETUP.md for detailed instructions."
    exit 1
fi

