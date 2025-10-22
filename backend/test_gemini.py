#!/usr/bin/env python3
"""
Test script to verify Gemini API connectivity and available models.
"""

import os
from dotenv import load_dotenv
import google.generativeai as genai

# Load environment variables
load_dotenv()

api_key = os.getenv('GEMINI_API_KEY')

if not api_key:
    print("❌ GEMINI_API_KEY not found in .env file")
    print("Please add your API key to backend/.env:")
    print("GEMINI_API_KEY=your_actual_api_key_here")
    exit(1)

print(f"✓ API Key found (starts with: {api_key[:20]}...)")
print()

# Configure the API
genai.configure(api_key=api_key)

print("🔍 Testing Gemini API connectivity...")
print("-" * 50)

# List of models to test
models_to_test = [
    "gemini-pro",
    "gemini-1.5-flash",
    "gemini-1.5-pro"
]

working_models = []

for model_name in models_to_test:
    print(f"\nTesting model: {model_name}")
    try:
        model = genai.GenerativeModel(model_name)
        response = model.generate_content("Say 'Hello' in one word.")
        print(f"✅ {model_name} - WORKS")
        print(f"   Response: {response.text}")
        working_models.append(model_name)
    except Exception as e:
        print(f"❌ {model_name} - FAILED")
        print(f"   Error: {str(e)}")

print()
print("=" * 50)
print("📊 Summary:")
print(f"   Working models: {len(working_models)}/{len(models_to_test)}")

if working_models:
    print("\n✅ Working models:")
    for model in working_models:
        print(f"   - {model}")
else:
    print("\n❌ No models are working!")
    print("\nPossible issues:")
    print("1. Invalid API key")
    print("2. API key doesn't have access to Gemini models")
    print("3. Billing not enabled for your Google Cloud project")
    print("4. Regional restrictions")
    print("\nHow to fix:")
    print("1. Go to https://makersuite.google.com/app/apikey")
    print("2. Generate a new API key")
    print("3. Make sure it's for the Gemini API (not older PaLM)")
    print("4. Update backend/.env with the new key")

print()
print("=" * 50)

