"""
Tool Registry for Cogniverse v2.0
Manages all available tools and their execution.
"""

from typing import Dict, List, Optional, Any
from .base_tool import BaseTool, ToolResult
import logging

logger = logging.getLogger(__name__)


class ToolRegistry:
    """
    Central registry for all tools in Cogniverse v2.0.
    Handles tool registration, discovery, and execution.
    """
    
    def __init__(self):
        self._tools: Dict[str, BaseTool] = {}
        self._tools_by_category: Dict[str, List[str]] = {}
    
    def register(self, tool: BaseTool) -> None:
        """Register a tool in the registry."""
        tool_name = tool.name
        
        if tool_name in self._tools:
            logger.warning(f"Tool {tool_name} already registered. Overwriting.")
        
        self._tools[tool_name] = tool
        
        # Add to category index
        category = tool.category.value
        if category not in self._tools_by_category:
            self._tools_by_category[category] = []
        if tool_name not in self._tools_by_category[category]:
            self._tools_by_category[category].append(tool_name)
        
        logger.info(f"Registered tool: {tool_name} ({category})")
    
    def get_tool(self, tool_name: str) -> Optional[BaseTool]:
        """Get a tool by name."""
        return self._tools.get(tool_name)
    
    def get_all_tools(self) -> List[BaseTool]:
        """Get all registered tools."""
        return list(self._tools.values())
    
    def get_tools_by_category(self, category: str) -> List[BaseTool]:
        """Get all tools in a specific category."""
        tool_names = self._tools_by_category.get(category, [])
        return [self._tools[name] for name in tool_names if name in self._tools]
    
    def get_tools_for_role(self, role_tools: List[str]) -> List[BaseTool]:
        """Get tools available for a specific role."""
        return [self._tools[name] for name in role_tools if name in self._tools]
    
    async def execute_tool(
        self,
        tool_name: str,
        parameters: Dict[str, Any]
    ) -> ToolResult:
        """
        Execute a tool with given parameters.
        Returns ToolResult with success status and data.
        """
        tool = self.get_tool(tool_name)
        
        if not tool:
            return ToolResult(
                success=False,
                data=None,
                error=f"Tool '{tool_name}' not found"
            )
        
        # Validate parameters
        is_valid, error = tool.validate_parameters(parameters)
        if not is_valid:
            return ToolResult(
                success=False,
                data=None,
                error=f"Invalid parameters: {error}"
            )
        
        # Execute tool
        try:
            result = await tool.execute(**parameters)
            logger.info(f"Tool {tool_name} executed successfully")
            return result
        except Exception as e:
            logger.error(f"Tool {tool_name} execution failed: {str(e)}")
            return ToolResult(
                success=False,
                data=None,
                error=f"Tool execution error: {str(e)}"
            )
    
    def get_tools_schema(self, tool_names: Optional[List[str]] = None) -> List[Dict[str, Any]]:
        """
        Get OpenAI function calling schema for tools.
        If tool_names provided, only return those tools.
        Otherwise return all tools.
        """
        if tool_names:
            tools = [self._tools[name] for name in tool_names if name in self._tools]
        else:
            tools = self.get_all_tools()
        
        return [tool.get_schema() for tool in tools]
    
    def get_available_tools_info(self) -> List[Dict[str, Any]]:
        """Get information about all available tools."""
        return [tool.to_dict() for tool in self.get_all_tools()]
    
    def get_tool_names(self) -> List[str]:
        """Get list of all registered tool names."""
        return list(self._tools.keys())
    
    def is_tool_available(self, tool_name: str) -> bool:
        """Check if a tool is registered and available."""
        return tool_name in self._tools


# Global registry instance
_registry = ToolRegistry()


def get_registry() -> ToolRegistry:
    """Get the global tool registry instance."""
    return _registry


def register_tool(tool: BaseTool) -> None:
    """Register a tool in the global registry."""
    _registry.register(tool)

