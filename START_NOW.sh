#!/bin/bash

echo "🚀 Starting Cogniverse v2.0..."
echo ""

# Activate conda environment
echo "📦 Activating conda environment..."
source ~/miniconda3/etc/profile.d/conda.sh
conda activate ai-tutorial

# Navigate to backend
cd "/Users/mac/dev/AI/Advanced GenAI/cogniverse-v1/backend"

# Start server
echo "🔧 Starting backend..."
python main.py

