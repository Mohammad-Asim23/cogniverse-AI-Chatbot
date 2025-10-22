"""
Chart and Diagram Analysis using image processing.
Week 4: Multi-Modal Processing
"""

from typing import Dict, Any
from multimodal.image_processor import ImageProcessor
import logging

logger = logging.getLogger(__name__)


class ChartAnalyzer:
    """
    Analyze charts and diagrams.
    
    Features:
    - Chart type detection
    - Data extraction from visual charts
    - Trend analysis
    - Key insights extraction
    """
    
    def __init__(self, image_processor: ImageProcessor):
        """
        Initialize Chart Analyzer.
        
        Args:
            image_processor: Image processor instance
        """
        self.image_processor = image_processor
    
    async def analyze_chart(self, chart_path: str) -> Dict[str, Any]:
        """
        Analyze chart and extract insights.
        
        Args:
            chart_path: Path to chart image
            
        Returns:
            Analysis result
        """
        query = """
Analyze this chart or diagram. Provide:
1. Chart type (bar, line, pie, scatter, etc.)
2. What data is being shown
3. Key trends or patterns
4. Main insights
5. Any notable data points

Be specific and detailed.
        """
        
        result = await self.image_processor.analyze_image(chart_path, query)
        
        if result.get("success"):
            # Parse the description to extract structured data
            description = result.get("description", "")
            
            return {
                "success": True,
                "analysis": description,
                "chart_path": chart_path,
                "insights": self._extract_insights(description)
            }
        
        return result
    
    async def extract_data(self, chart_path: str) -> Dict[str, Any]:
        """
        Extract data values from chart.
        
        Args:
            chart_path: Path to chart image
            
        Returns:
            Extracted data
        """
        query = """
Extract the specific data values from this chart.
List all data points, labels, and values you can identify.
Format as clearly as possible.
        """
        
        return await self.image_processor.analyze_image(chart_path, query)
    
    async def compare_charts(
        self,
        chart1_path: str,
        chart2_path: str
    ) -> Dict[str, Any]:
        """
        Compare two charts.
        
        Args:
            chart1_path: First chart
            chart2_path: Second chart
            
        Returns:
            Comparison analysis
        """
        # Analyze both charts
        analysis1 = await self.analyze_chart(chart1_path)
        analysis2 = await self.analyze_chart(chart2_path)
        
        if not (analysis1.get("success") and analysis2.get("success")):
            return {
                "success": False,
                "error": "Failed to analyze one or both charts"
            }
        
        return {
            "success": True,
            "chart1_analysis": analysis1.get("analysis"),
            "chart2_analysis": analysis2.get("analysis"),
            "comparison": "Both charts analyzed. Compare the insights above."
        }
    
    def _extract_insights(self, description: str) -> list[str]:
        """
        Extract key insights from description.
        
        Args:
            description: Chart description
            
        Returns:
            List of insights
        """
        insights = []
        
        # Simple extraction: look for sentences with key insight words
        insight_markers = ["trend", "increase", "decrease", "shows", "indicates", 
                          "suggests", "highest", "lowest", "significant"]
        
        sentences = description.split(". ")
        for sentence in sentences:
            if any(marker in sentence.lower() for marker in insight_markers):
                insights.append(sentence.strip())
        
        return insights[:5]  # Top 5 insights

