"""
Tool Agent - External tool execution and management.
Week 2: Multi-Agent System
"""

from typing import Dict, Any, List, Optional
from agents.base_agent import BaseAgent, AgentRole, AgentResult
from tools.tool_registry import ToolRegistry
from tools.base_tool import BaseTool
import logging

logger = logging.getLogger(__name__)


class ToolAgent(BaseAgent):
    """
    Executes external tools and manages tool interactions.
    
    Responsibilities:
    - Select appropriate tools
    - Execute tool calls
    - Handle tool errors
    - Format tool results
    - Chain multiple tool calls
    - Validate tool outputs
    """
    
    def __init__(self, tool_registry: ToolRegistry):
        """
        Initialize Tool Agent.
        
        Args:
            tool_registry: Registry of available tools
        """
        super().__init__(name="ToolAgent", role=AgentRole.TOOL)
        self.tool_registry = tool_registry
        self.tool_execution_history: List[Dict[str, Any]] = []
    
    def get_capabilities(self) -> List[str]:
        """Get agent capabilities."""
        base_capabilities = [
            "Tool selection and execution",
            "Error handling",
            "Result formatting",
            "Tool chaining"
        ]
        
        # Add available tools
        available_tools = [tool.name for tool in self.tool_registry.get_all_tools()]
        base_capabilities.append(f"Available tools: {', '.join(available_tools)}")
        
        return base_capabilities
    
    async def process(self, input_data: Dict[str, Any]) -> AgentResult:
        """
        Process tool execution request.
        
        Args:
            input_data: Dict with 'tool_name', 'tool_args', or 'tool_request'
            
        Returns:
            AgentResult with tool execution results
        """
        tool_name = input_data.get("tool_name")
        tool_args = input_data.get("tool_args", {})
        tool_request = input_data.get("tool_request")  # Natural language request
        
        try:
            # If natural language request, determine tool
            if tool_request and not tool_name:
                tool_name, tool_args = await self._parse_tool_request(tool_request)
            
            if not tool_name:
                return self._create_error_result("No tool specified")
            
            # Get tool
            tool = self.tool_registry.get_tool(tool_name)
            if not tool:
                available = [t.name for t in self.tool_registry.get_all_tools()]
                return self._create_error_result(
                    f"Tool '{tool_name}' not found. Available: {', '.join(available)}"
                )
            
            # Execute tool
            logger.info(f"Executing tool: {tool_name} with args: {tool_args}")
            result = await tool.run(**tool_args)
            
            # Record execution
            self._record_execution(tool_name, tool_args, result)
            
            # Format result
            formatted_result = self._format_tool_result(tool_name, result)
            
            return self._create_success_result(
                data=formatted_result,
                confidence=0.9 if result.get("success", False) else 0.3,
                metadata={
                    "tool_name": tool_name,
                    "tool_args": tool_args,
                    "execution_count": len(self.tool_execution_history)
                }
            )
            
        except Exception as e:
            logger.error(f"Tool execution failed: {e}")
            return self._create_error_result(f"Tool execution failed: {str(e)}")
    
    async def _parse_tool_request(self, request: str) -> tuple[Optional[str], Dict[str, Any]]:
        """
        Parse natural language tool request.
        
        Args:
            request: Natural language request
            
        Returns:
            Tuple of (tool_name, tool_args)
        """
        request_lower = request.lower()
        
        # Simple keyword matching
        if "search web" in request_lower or "google" in request_lower:
            return "web_search", {"query": request}
        elif "wikipedia" in request_lower:
            return "wikipedia_search", {"query": request}
        elif "pubmed" in request_lower or "medical" in request_lower:
            return "pubmed_search", {"query": request}
        elif "arxiv" in request_lower or "paper" in request_lower:
            return "arxiv_search", {"query": request}
        elif "stack overflow" in request_lower or "coding" in request_lower:
            return "stackoverflow_search", {"query": request}
        elif "calculate" in request_lower or "math" in request_lower:
            # Extract expression
            expression = request.split("calculate")[-1].strip()
            return "calculator", {"expression": expression}
        else:
            # Default to web search
            return "web_search", {"query": request}
    
    def _record_execution(
        self, 
        tool_name: str, 
        tool_args: Dict[str, Any], 
        result: Dict[str, Any]
    ) -> None:
        """
        Record tool execution in history.
        
        Args:
            tool_name: Name of executed tool
            tool_args: Tool arguments
            result: Tool result
        """
        self.tool_execution_history.append({
            "tool": tool_name,
            "args": tool_args,
            "success": result.get("success", False),
            "timestamp": "now"  # TODO: Add actual timestamp
        })
    
    def _format_tool_result(self, tool_name: str, result: Dict[str, Any]) -> Dict[str, Any]:
        """
        Format tool result for consumption by other agents.
        
        Args:
            tool_name: Tool name
            result: Raw tool result
            
        Returns:
            Formatted result
        """
        formatted = {
            "tool": tool_name,
            "success": result.get("success", False),
            "error": result.get("error"),
            "data": result.get("results") or result.get("result") or result.get("data")
        }
        
        # Add tool-specific formatting
        if tool_name == "web_search" and formatted["data"]:
            # Format web search results
            results = formatted["data"]
            formatted["summary"] = f"Found {len(results)} results"
            formatted["top_result"] = results[0] if results else None
        
        return formatted
    
    async def chain_tools(
        self, 
        tool_chain: List[Dict[str, Any]]
    ) -> AgentResult:
        """
        Execute a chain of tool calls.
        
        Args:
            tool_chain: List of tool specifications [{"tool": "name", "args": {...}}, ...]
            
        Returns:
            AgentResult with chained results
        """
        results = []
        
        for i, tool_spec in enumerate(tool_chain):
            tool_name = tool_spec.get("tool")
            tool_args = tool_spec.get("args", {})
            
            # Execute tool
            result = await self.process({
                "tool_name": tool_name,
                "tool_args": tool_args
            })
            
            results.append({
                "step": i + 1,
                "tool": tool_name,
                "result": result.data if result.success else None,
                "error": result.error
            })
            
            # Stop chain if a tool fails
            if not result.success:
                logger.warning(f"Tool chain stopped at step {i+1} due to error")
                break
        
        # Calculate overall success
        all_success = all(r.get("result") is not None for r in results)
        
        return AgentResult(
            success=all_success,
            data={
                "chain_results": results,
                "steps_completed": len(results),
                "steps_total": len(tool_chain)
            },
            metadata={"chain_length": len(tool_chain)}
        )
    
    def get_available_tools(self) -> List[Dict[str, Any]]:
        """
        Get list of available tools with descriptions.
        
        Returns:
            List of tool information
        """
        tools = self.tool_registry.get_all_tools()
        return [
            {
                "name": tool.name,
                "description": tool.description,
                "category": tool.category.value
            }
            for tool in tools
        ]
    
    def get_execution_history(self) -> List[Dict[str, Any]]:
        """Get tool execution history."""
        return self.tool_execution_history.copy()
    
    def clear_history(self) -> None:
        """Clear execution history."""
        self.tool_execution_history = []
        logger.info("Tool execution history cleared")

