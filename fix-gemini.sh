#!/bin/bash

echo "🔧 Fixing Gemini API Issue..."
echo ""

cd "/Users/mac/dev/AI/Advanced GenAI/cogniverse-v1/backend"

# Activate virtual environment
if [ -f "venv/bin/activate" ]; then
    source venv/bin/activate
    echo "✓ Virtual environment activated"
else
    echo "❌ Virtual environment not found. Please run from backend directory."
    exit 1
fi

# Upgrade google-generativeai
echo ""
echo "Upgrading google-generativeai package..."
pip install --upgrade google-generativeai

echo ""
echo "✅ Fix applied!"
echo ""
echo "📝 Changes made:"
echo "  1. Updated model names to: gemini-pro, gemini-1.5-flash-latest"
echo "  2. Upgraded google-generativeai package"
echo ""
echo "🔄 Please restart the backend:"
echo "  python main.py"
echo ""
echo "Then refresh your browser and try again!"

