"""
Image Processing using Gemini Vision API.
Week 4: Multi-Modal Processing
"""

from typing import Dict, Any, Optional
from PIL import Image
import google.generativeai as genai
from config import settings
import logging
import os

logger = logging.getLogger(__name__)


class ImageProcessor:
    """
    Process and analyze images using Gemini Vision.
    
    Features:
    - Image understanding
    - Visual question answering
    - Object detection descriptions
    - Scene understanding
    - OCR capabilities (via Vision API)
    """
    
    def __init__(self, api_key: Optional[str] = None):
        """
        Initialize Image Processor.
        
        Args:
            api_key: Gemini API key (uses settings if not provided)
        """
        self.api_key = api_key or settings.gemini_api_key
        
        if self.api_key:
            genai.configure(api_key=self.api_key)
            self.model = genai.GenerativeModel('gemini-2.0-flash-exp')
            logger.info("Image processor initialized with Gemini Vision")
        else:
            self.model = None
            logger.warning("No API key provided, image processing disabled")
    
    async def analyze_image(
        self,
        image_path: str,
        query: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Analyze image and answer questions about it.
        
        Args:
            image_path: Path to image file
            query: Optional question about the image
            
        Returns:
            Analysis result dictionary
        """
        if not self.model:
            return {
                "success": False,
                "error": "Image processor not initialized (no API key)"
            }
        
        if not os.path.exists(image_path):
            return {
                "success": False,
                "error": f"Image not found: {image_path}"
            }
        
        try:
            # Load image
            img = Image.open(image_path)
            
            # Prepare prompt
            if query:
                prompt = query
            else:
                prompt = "Describe this image in detail. What do you see?"
            
            # Generate response
            response = self.model.generate_content([prompt, img])
            
            return {
                "success": True,
                "description": response.text,
                "image_path": image_path,
                "query": query,
                "image_size": img.size
            }
            
        except Exception as e:
            logger.error(f"Image analysis failed: {e}")
            return {
                "success": False,
                "error": str(e),
                "image_path": image_path
            }
    
    async def extract_text_from_image(self, image_path: str) -> Dict[str, Any]:
        """
        Extract text from image (OCR via Vision API).
        
        Args:
            image_path: Path to image
            
        Returns:
            Extracted text
        """
        return await self.analyze_image(
            image_path,
            query="Extract all text from this image. Return only the text, nothing else."
        )
    
    async def answer_visual_question(
        self,
        image_path: str,
        question: str
    ) -> Dict[str, Any]:
        """
        Answer specific question about image.
        
        Args:
            image_path: Path to image
            question: Question to answer
            
        Returns:
            Answer dictionary
        """
        return await self.analyze_image(image_path, query=question)
    
    async def batch_analyze(
        self,
        image_paths: list[str],
        query: Optional[str] = None
    ) -> list[Dict[str, Any]]:
        """
        Analyze multiple images.
        
        Args:
            image_paths: List of image paths
            query: Optional question for all images
            
        Returns:
            List of analysis results
        """
        results = []
        for image_path in image_paths:
            result = await self.analyze_image(image_path, query)
            results.append(result)
        
        return results
    
    def is_available(self) -> bool:
        """Check if image processing is available."""
        return self.model is not None

