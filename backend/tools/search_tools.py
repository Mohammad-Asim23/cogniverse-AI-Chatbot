"""
Search Tools for Cogniverse v2.0
Web search, Wikipedia, and general search capabilities.
"""

from .base_tool import BaseTool, ToolResult, ToolCategory
from typing import Dict, Any
import asyncio
import logging

logger = logging.getLogger(__name__)


class WebSearchTool(BaseTool):
    """
    Web search using DuckDuckGo (free, no API key required).
    """
    
    def _get_name(self) -> str:
        return "web_search"
    
    def _get_description(self) -> str:
        return "Search the web for current information using DuckDuckGo. Returns top search results with titles, snippets, and URLs."
    
    def _get_category(self) -> ToolCategory:
        return ToolCategory.SEARCH
    
    def _get_parameters(self) -> Dict[str, Any]:
        return {
            "query": {
                "type": "string",
                "description": "The search query",
                "required": True
            },
            "max_results": {
                "type": "integer",
                "description": "Maximum number of results to return (default: 5)",
                "required": False
            }
        }
    
    async def execute(self, query: str, max_results: int = 5) -> ToolResult:
        """Execute web search using DuckDuckGo."""
        try:
            # Use duckduckgo_search library
            from duckduckgo_search import DDGS
            
            results = []
            with DDGS() as ddgs:
                search_results = list(ddgs.text(query, max_results=max_results))
                
                for result in search_results:
                    results.append({
                        "title": result.get("title", ""),
                        "snippet": result.get("body", ""),
                        "url": result.get("href", "")
                    })
            
            return ToolResult(
                success=True,
                data={
                    "query": query,
                    "results": results,
                    "count": len(results)
                },
                metadata={"source": "DuckDuckGo"}
            )
            
        except ImportError:
            return ToolResult(
                success=False,
                data=None,
                error="duckduckgo-search library not installed. Run: pip install duckduckgo-search"
            )
        except Exception as e:
            logger.error(f"Web search failed: {str(e)}")
            return ToolResult(
                success=False,
                data=None,
                error=f"Web search error: {str(e)}"
            )


class WikipediaTool(BaseTool):
    """
    Wikipedia search and article retrieval (free).
    """
    
    def _get_name(self) -> str:
        return "wikipedia"
    
    def _get_description(self) -> str:
        return "Search Wikipedia and retrieve article summaries. Returns article content, URL, and related topics."
    
    def _get_category(self) -> ToolCategory:
        return ToolCategory.SEARCH
    
    def _get_parameters(self) -> Dict[str, Any]:
        return {
            "query": {
                "type": "string",
                "description": "The topic to search for on Wikipedia",
                "required": True
            },
            "sentences": {
                "type": "integer",
                "description": "Number of sentences to return in summary (default: 3)",
                "required": False
            }
        }
    
    async def execute(self, query: str, sentences: int = 3) -> ToolResult:
        """Execute Wikipedia search."""
        try:
            import wikipedia
            
            # Search for the topic
            search_results = wikipedia.search(query, results=3)
            
            if not search_results:
                return ToolResult(
                    success=False,
                    data=None,
                    error=f"No Wikipedia articles found for '{query}'"
                )
            
            # Get the first result
            page = wikipedia.page(search_results[0], auto_suggest=False)
            
            # Get summary
            summary = wikipedia.summary(search_results[0], sentences=sentences, auto_suggest=False)
            
            return ToolResult(
                success=True,
                data={
                    "title": page.title,
                    "summary": summary,
                    "url": page.url,
                    "related_topics": search_results[1:] if len(search_results) > 1 else []
                },
                metadata={"source": "Wikipedia"}
            )
            
        except wikipedia.exceptions.DisambiguationError as e:
            # Multiple possible pages
            return ToolResult(
                success=True,
                data={
                    "title": query,
                    "summary": f"Multiple topics found. Please be more specific. Options: {', '.join(e.options[:5])}",
                    "options": e.options[:10]
                },
                metadata={"source": "Wikipedia", "disambiguation": True}
            )
        except wikipedia.exceptions.PageError:
            return ToolResult(
                success=False,
                data=None,
                error=f"No Wikipedia page found for '{query}'"
            )
        except ImportError:
            return ToolResult(
                success=False,
                data=None,
                error="wikipedia library not installed. Run: pip install wikipedia"
            )
        except Exception as e:
            logger.error(f"Wikipedia search failed: {str(e)}")
            return ToolResult(
                success=False,
                data=None,
                error=f"Wikipedia error: {str(e)}"
            )

