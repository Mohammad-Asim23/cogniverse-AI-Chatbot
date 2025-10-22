import httpx
from typing import List, Dict, Any, AsyncGenerator
import google.generativeai as genai
from config import settings


class LLMService:
    """Service for interacting with LLM models (Gemma local via Ollama and Gemini cloud)."""
    
    def __init__(self):
        self.ollama_host = settings.ollama_host
        
        # Initialize Gemini if API key is available
        if settings.gemini_api_key:
            genai.configure(api_key=settings.gemini_api_key)
    
    async def generate_answer(
        self,
        context: str,
        query: str,
        model: str = "gemma3:4b"
    ) -> str:
        """
        Generate an answer using the specified LLM model.
        """
        # Build the prompt
        prompt = self._build_prompt(context, query)
        
        # Route to appropriate model
        if model.startswith("gemini"):
            return await self._generate_with_gemini(prompt, model)
        else:
            # Default to Ollama (for Gemma or other local models)
            return await self._generate_with_ollama(prompt, model)
    
    async def stream_answer(
        self,
        context: str,
        query: str,
        model: str = "gemma3:4b"
    ) -> AsyncGenerator[str, None]:
        """
        Stream the answer generation.
        """
        prompt = self._build_prompt(context, query)
        
        if model.startswith("gemini"):
            async for chunk in self._stream_gemini(prompt, model):
                yield chunk
        else:
            async for chunk in self._stream_ollama(prompt, model):
                yield chunk
    
    def _build_prompt(self, context: str, query: str) -> str:
        """
        Build a comprehensive prompt with context.
        """
        prompt = f"""You are Cogniverse, an intelligent assistant that provides accurate, context-aware answers.

Context Information:
{context}

User Query: {query}

Instructions:
- Provide a clear, accurate answer based on the context provided
- If the context doesn't contain enough information, say so honestly
- Cite sources when possible
- Be concise but comprehensive

Answer:"""
        return prompt
    
    async def _generate_with_ollama(self, prompt: str, model: str) -> str:
        """Generate answer using Ollama (local model)."""
        try:
            async with httpx.AsyncClient(timeout=60.0) as client:
                response = await client.post(
                    f"{self.ollama_host}/api/generate",
                    json={
                        "model": model,
                        "prompt": prompt,
                        "stream": False
                    }
                )
                response.raise_for_status()
                result = response.json()
                return result.get("response", "")
        except Exception as e:
            return f"Error generating answer with Ollama: {str(e)}"
    
    async def _stream_ollama(self, prompt: str, model: str) -> AsyncGenerator[str, None]:
        """Stream answer from Ollama."""
        try:
            async with httpx.AsyncClient(timeout=60.0) as client:
                async with client.stream(
                    "POST",
                    f"{self.ollama_host}/api/generate",
                    json={
                        "model": model,
                        "prompt": prompt,
                        "stream": True
                    }
                ) as response:
                    async for line in response.aiter_lines():
                        if line:
                            import json
                            data = json.loads(line)
                            if "response" in data:
                                yield data["response"]
        except Exception as e:
            yield f"Error: {str(e)}"
    
    async def _generate_with_gemini(self, prompt: str, model: str) -> str:
        """Generate answer using Gemini API."""
        try:
            if not settings.gemini_api_key:
                return "Gemini API key not configured"
            
            # Map friendly names to actual Gemini 2.5 API model names
            model_mapping = {
                "gemini-pro": "gemini-2.5-pro",
                "gemini-flash": "gemini-2.5-flash",
                "gemini-2.5-pro": "gemini-2.5-pro",
                "gemini-2.5-flash": "gemini-2.5-flash"
            }
            
            api_model_name = model_mapping.get(model, "gemini-2.5-flash")
            
            gemini_model = genai.GenerativeModel(api_model_name)
            response = gemini_model.generate_content(prompt)
            return response.text
        except Exception as e:
            return f"Error generating answer with Gemini: {str(e)}"
    
    async def _stream_gemini(self, prompt: str, model: str) -> AsyncGenerator[str, None]:
        """Stream answer from Gemini."""
        try:
            if not settings.gemini_api_key:
                yield "Gemini API key not configured"
                return
            
            # Map friendly names to actual Gemini 2.5 API model names
            model_mapping = {
                "gemini-pro": "gemini-2.5-pro",
                "gemini-flash": "gemini-2.5-flash",
                "gemini-2.5-pro": "gemini-2.5-pro",
                "gemini-2.5-flash": "gemini-2.5-flash"
            }
            
            api_model_name = model_mapping.get(model, "gemini-2.5-flash")
            
            gemini_model = genai.GenerativeModel(api_model_name)
            response = gemini_model.generate_content(prompt, stream=True)
            
            for chunk in response:
                if chunk.text:
                    yield chunk.text
        except Exception as e:
            yield f"Error: {str(e)}"
    
    async def get_available_models(self) -> List[Dict[str, Any]]:
        """Get list of available models."""
        models = []
        
        # Check Ollama models
        try:
            async with httpx.AsyncClient(timeout=5.0) as client:
                response = await client.get(f"{self.ollama_host}/api/tags")
                if response.status_code == 200:
                    ollama_models = response.json().get("models", [])
                    for model in ollama_models:
                        models.append({
                            "name": model["name"],
                            "type": "local (Ollama)",
                            "available": True
                        })
        except:
            # Ollama not available
            models.append({
                "name": "gemma3:4b",
                "type": "local (Ollama)",
                "available": False
            })
        
        # Check Gemini - use Gemini 2.5 models
        if settings.gemini_api_key:
            models.extend([
                {"name": "gemini-2.5-flash", "type": "cloud (Gemini 2.5 Flash)", "available": True},
                {"name": "gemini-2.5-pro", "type": "cloud (Gemini 2.5 Pro)", "available": True}
            ])
        
        return models

