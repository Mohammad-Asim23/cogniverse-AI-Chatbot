"""
Tool Loader for Cogniverse v2.0
Initializes and registers all available tools.
"""

from .tool_registry import get_registry
from .search_tools import WebSearchTool, WikipediaTool
from .research_tools import PubMedTool, ArxivTool, StackOverflowTool
from .utility_tools import CalculatorTool
import logging

logger = logging.getLogger(__name__)


def initialize_tools():
    """
    Initialize and register all available tools.
    Called on application startup.
    """
    registry = get_registry()
    
    # Search tools
    registry.register(WebSearchTool())
    registry.register(WikipediaTool())
    
    # Research tools
    registry.register(PubMedTool())
    registry.register(ArxivTool())
    registry.register(StackOverflowTool())
    
    # Utility tools
    registry.register(CalculatorTool())
    
    logger.info(f"Initialized {len(registry.get_all_tools())} tools")
    
    # Log available tools
    for tool in registry.get_all_tools():
        logger.info(f"  - {tool.name} ({tool.category.value})")
    
    return registry


def get_tools_for_role(role: str) -> list:
    """Get tool names available for a specific role."""
    from role_config.roles import get_role_tools
    return get_role_tools(role)

