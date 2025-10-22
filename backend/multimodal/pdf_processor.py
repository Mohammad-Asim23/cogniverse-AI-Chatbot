"""
PDF Processing with table extraction and text parsing.
Week 4: Multi-Modal Processing
"""

from typing import Dict, Any, List
import logging

logger = logging.getLogger(__name__)

# Try to import pdfplumber, fall back to basic processing
try:
    import pdfplumber
    PDFPLUMBER_AVAILABLE = True
except ImportError:
    PDFPLUMBER_AVAILABLE = False
    logger.warning("pdfplumber not available, using basic PDF processing")


class PDFProcessor:
    """
    Advanced PDF processing with table extraction.
    
    Features:
    - Text extraction
    - Table detection and extraction
    - Page-by-page processing
    - Metadata extraction
    """
    
    def __init__(self):
        """Initialize PDF Processor."""
        self.available = PDFPLUMBER_AVAILABLE
    
    def extract_text_and_tables(self, pdf_path: str) -> Dict[str, Any]:
        """
        Extract text and tables from PDF.
        
        Args:
            pdf_path: Path to PDF file
            
        Returns:
            Extracted content dictionary
        """
        if not self.available:
            return {
                "success": False,
                "error": "pdfplumber not installed. Install with: pip install pdfplumber"
            }
        
        try:
            with pdfplumber.open(pdf_path) as pdf:
                text = ""
                tables = []
                
                for page_num, page in enumerate(pdf.pages, 1):
                    # Extract text
                    page_text = page.extract_text() or ""
                    text += f"\n--- Page {page_num} ---\n{page_text}"
                    
                    # Extract tables
                    page_tables = page.extract_tables()
                    for table_num, table in enumerate(page_tables, 1):
                        tables.append({
                            "page": page_num,
                            "table_number": table_num,
                            "data": table
                        })
                
                return {
                    "success": True,
                    "text": text.strip(),
                    "tables": tables,
                    "pages": len(pdf.pages),
                    "table_count": len(tables)
                }
                
        except Exception as e:
            logger.error(f"PDF processing failed: {e}")
            return {
                "success": False,
                "error": str(e)
            }
    
    def extract_text_only(self, pdf_path: str) -> Dict[str, Any]:
        """
        Extract only text from PDF.
        
        Args:
            pdf_path: Path to PDF file
            
        Returns:
            Extracted text
        """
        result = self.extract_text_and_tables(pdf_path)
        
        if result.get("success"):
            return {
                "success": True,
                "text": result.get("text", ""),
                "pages": result.get("pages", 0)
            }
        
        return result
    
    def extract_tables_only(self, pdf_path: str) -> Dict[str, Any]:
        """
        Extract only tables from PDF.
        
        Args:
            pdf_path: Path to PDF file
            
        Returns:
            Extracted tables
        """
        result = self.extract_text_and_tables(pdf_path)
        
        if result.get("success"):
            return {
                "success": True,
                "tables": result.get("tables", []),
                "table_count": result.get("table_count", 0)
            }
        
        return result
    
    def get_metadata(self, pdf_path: str) -> Dict[str, Any]:
        """
        Get PDF metadata.
        
        Args:
            pdf_path: Path to PDF file
            
        Returns:
            PDF metadata
        """
        if not self.available:
            return {"success": False, "error": "pdfplumber not available"}
        
        try:
            with pdfplumber.open(pdf_path) as pdf:
                return {
                    "success": True,
                    "metadata": pdf.metadata,
                    "pages": len(pdf.pages)
                }
        except Exception as e:
            return {"success": False, "error": str(e)}
    
    def is_available(self) -> bool:
        """Check if PDF processing is available."""
        return self.available

