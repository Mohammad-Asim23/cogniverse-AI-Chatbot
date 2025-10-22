#!/usr/bin/env python3
"""
List all available Gemini models from the API.
"""

import os
from dotenv import load_dotenv
import google.generativeai as genai

# Load environment variables
load_dotenv()

api_key = os.getenv('GEMINI_API_KEY')

if not api_key:
    print("❌ GEMINI_API_KEY not found")
    exit(1)

print("🔍 Listing all available Gemini models...")
print("=" * 70)

# Configure the API
genai.configure(api_key=api_key)

try:
    # List all available models
    models = genai.list_models()
    
    generation_models = []
    
    for model in models:
        # Check if model supports generateContent
        if 'generateContent' in model.supported_generation_methods:
            generation_models.append(model)
            print(f"\n✅ {model.name}")
            print(f"   Display Name: {model.display_name}")
            print(f"   Description: {model.description[:100]}..." if len(model.description) > 100 else f"   Description: {model.description}")
            print(f"   Supported methods: {', '.join(model.supported_generation_methods)}")
    
    print("\n" + "=" * 70)
    print(f"📊 Found {len(generation_models)} models that support generateContent")
    
    if generation_models:
        print("\n✨ Use these model names in your code:")
        for model in generation_models:
            # Extract just the model name (remove "models/" prefix)
            model_name = model.name.replace('models/', '')
            print(f"   - {model_name}")
    
except Exception as e:
    print(f"❌ Error listing models: {str(e)}")
    print("\nThis might mean:")
    print("1. Your API key is invalid")
    print("2. You need to enable the Gemini API in your Google Cloud project")
    print("3. There's a network/connectivity issue")

print()

