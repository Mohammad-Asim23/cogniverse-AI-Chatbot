"""
Base Tool Class for Cogniverse v2.0
All tools inherit from this base class.
"""

from abc import ABC, abstractmethod
from typing import Dict, Any, List, Optional
from dataclasses import dataclass
from enum import Enum


class ToolCategory(Enum):
    """Tool categories for organization."""
    SEARCH = "search"
    RESEARCH = "research"
    CODE = "code"
    CALCULATION = "calculation"
    ANALYSIS = "analysis"
    CONTENT = "content"


@dataclass
class ToolResult:
    """Result from tool execution."""
    success: bool
    data: Any
    error: Optional[str] = None
    metadata: Optional[Dict[str, Any]] = None
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "success": self.success,
            "data": self.data,
            "error": self.error,
            "metadata": self.metadata or {}
        }


class BaseTool(ABC):
    """
    Base class for all tools in Cogniverse v2.0.
    
    Each tool must implement:
    - name: Tool identifier
    - description: What the tool does
    - parameters: Required/optional parameters
    - execute: Main tool logic
    """
    
    def __init__(self):
        self.name = self._get_name()
        self.description = self._get_description()
        self.category = self._get_category()
        self.parameters = self._get_parameters()
        self.requires_api_key = self._requires_api_key()
        self.api_key_name = self._get_api_key_name()
    
    @abstractmethod
    def _get_name(self) -> str:
        """Return tool name."""
        pass
    
    @abstractmethod
    def _get_description(self) -> str:
        """Return tool description."""
        pass
    
    @abstractmethod
    def _get_category(self) -> ToolCategory:
        """Return tool category."""
        pass
    
    @abstractmethod
    def _get_parameters(self) -> Dict[str, Any]:
        """
        Return parameter schema.
        Format: {
            "param_name": {
                "type": "string",
                "description": "Parameter description",
                "required": True
            }
        }
        """
        pass
    
    @abstractmethod
    async def execute(self, **kwargs) -> ToolResult:
        """
        Execute the tool with given parameters.
        Returns ToolResult with success status and data.
        """
        pass
    
    def _requires_api_key(self) -> bool:
        """Override if tool requires API key."""
        return False
    
    def _get_api_key_name(self) -> Optional[str]:
        """Override to specify API key name in env."""
        return None
    
    def validate_parameters(self, params: Dict[str, Any]) -> tuple[bool, Optional[str]]:
        """Validate provided parameters against schema."""
        for param_name, param_info in self.parameters.items():
            if param_info.get("required", False):
                if param_name not in params:
                    return False, f"Missing required parameter: {param_name}"
        return True, None
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert tool to dictionary for API responses."""
        return {
            "name": self.name,
            "description": self.description,
            "category": self.category.value,
            "parameters": self.parameters,
            "requires_api_key": self.requires_api_key,
            "api_key_name": self.api_key_name
        }
    
    def get_schema(self) -> Dict[str, Any]:
        """Get OpenAI function calling schema."""
        return {
            "name": self.name,
            "description": self.description,
            "parameters": {
                "type": "object",
                "properties": self.parameters,
                "required": [
                    name for name, info in self.parameters.items()
                    if info.get("required", False)
                ]
            }
        }

