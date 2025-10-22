#!/bin/bash

echo "🚀 Quick Install - Cogniverse v3.0"
echo "=================================="
echo ""

cd "/Users/mac/dev/AI/Advanced GenAI/cogniverse-v1/backend"

echo "📦 Installing dependencies (this takes 2-3 minutes)..."
echo ""

# Install with proper quoting for zsh
pip install "passlib[bcrypt]" "python-jose[cryptography]" bcrypt rank-bm25 pdfplumber Pillow

echo ""
echo "✅ Installation complete!"
echo ""
echo "🔐 Now run: python main.py"

