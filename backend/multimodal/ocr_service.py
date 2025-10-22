"""
OCR (Optical Character Recognition) Service.
Week 4: Multi-Modal Processing
"""

from typing import Dict, Any
import logging

logger = logging.getLogger(__name__)

# Try to import EasyOCR, fall back to basic processing
try:
    import easyocr
    OCR_AVAILABLE = True
except ImportError:
    OCR_AVAILABLE = False
    logger.warning("EasyOCR not available. Install with: pip install easyocr")


class OCRService:
    """
    OCR service for extracting text from images.
    
    Features:
    - Text extraction from images
    - Multi-language support (English by default)
    - Confidence scores
    - Bounding box information
    """
    
    def __init__(self, languages: list[str] = None):
        """
        Initialize OCR Service.
        
        Args:
            languages: List of language codes (default: ['en'])
        """
        self.languages = languages or ['en']
        self.reader = None
        
        if OCR_AVAILABLE:
            try:
                self.reader = easyocr.Reader(self.languages)
                logger.info(f"OCR initialized for languages: {self.languages}")
            except Exception as e:
                logger.error(f"Failed to initialize OCR: {e}")
                self.reader = None
        else:
            logger.warning("OCR not available")
    
    def extract_text(self, image_path: str, detail: int = 0) -> Dict[str, Any]:
        """
        Extract text from image.
        
        Args:
            image_path: Path to image file
            detail: Detail level (0=text only, 1=with confidence, 2=with bounding boxes)
            
        Returns:
            Extracted text and metadata
        """
        if not self.reader:
            return {
                "success": False,
                "error": "OCR not available. Install with: pip install easyocr"
            }
        
        try:
            # Perform OCR
            result = self.reader.readtext(image_path)
            
            # Format based on detail level
            if detail == 0:
                # Text only
                text = ' '.join([detection[1] for detection in result])
                return {
                    "success": True,
                    "text": text,
                    "detections": len(result)
                }
            
            elif detail == 1:
                # Text with confidence
                text_with_conf = [
                    {"text": detection[1], "confidence": detection[2]}
                    for detection in result
                ]
                return {
                    "success": True,
                    "text": ' '.join([d["text"] for d in text_with_conf]),
                    "details": text_with_conf,
                    "detections": len(result)
                }
            
            else:
                # Full details with bounding boxes
                full_details = [
                    {
                        "text": detection[1],
                        "confidence": detection[2],
                        "bounding_box": detection[0]
                    }
                    for detection in result
                ]
                return {
                    "success": True,
                    "text": ' '.join([d["text"] for d in full_details]),
                    "details": full_details,
                    "detections": len(result)
                }
                
        except Exception as e:
            logger.error(f"OCR extraction failed: {e}")
            return {
                "success": False,
                "error": str(e)
            }
    
    def batch_extract(
        self,
        image_paths: list[str],
        detail: int = 0
    ) -> list[Dict[str, Any]]:
        """
        Extract text from multiple images.
        
        Args:
            image_paths: List of image paths
            detail: Detail level
            
        Returns:
            List of extraction results
        """
        results = []
        for image_path in image_paths:
            result = self.extract_text(image_path, detail)
            results.append(result)
        
        return results
    
    def is_available(self) -> bool:
        """Check if OCR is available."""
        return self.reader is not None

