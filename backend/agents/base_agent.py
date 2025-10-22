"""
Base Agent class for all specialized agents.
Week 2: Multi-Agent System
"""

from abc import ABC, abstractmethod
from typing import Dict, Any, List, Optional
from dataclasses import dataclass
from enum import Enum
import logging

logger = logging.getLogger(__name__)


class AgentRole(Enum):
    """Defined agent roles in the system."""
    PLANNER = "planner"
    RETRIEVER = "retriever"
    REASONER = "reasoner"
    CRITIC = "critic"
    TOOL = "tool"
    DIALOGUE = "dialogue"


class AgentStatus(Enum):
    """Agent execution status."""
    IDLE = "idle"
    THINKING = "thinking"
    EXECUTING = "executing"
    COMPLETED = "completed"
    FAILED = "failed"


@dataclass
class AgentMessage:
    """Message exchanged between agents."""
    sender: str
    recipient: str
    content: Any
    message_type: str  # "query", "result", "error", "request"
    metadata: Optional[Dict[str, Any]] = None


@dataclass
class AgentResult:
    """Result from agent execution."""
    success: bool
    data: Any
    error: Optional[str] = None
    metadata: Optional[Dict[str, Any]] = None
    confidence: float = 0.0


class BaseAgent(ABC):
    """
    Abstract base class for all agents.
    
    All agents must implement:
    - process(): Main execution logic
    - get_capabilities(): List of agent capabilities
    """
    
    def __init__(self, name: str, role: AgentRole):
        """
        Initialize agent.
        
        Args:
            name: Agent name
            role: Agent role from AgentRole enum
        """
        self.name = name
        self.role = role
        self.status = AgentStatus.IDLE
        self.conversation_history: List[AgentMessage] = []
        self.execution_count = 0
        self.logger = logging.getLogger(f"Agent.{name}")
    
    @abstractmethod
    async def process(self, input_data: Dict[str, Any]) -> AgentResult:
        """
        Process input and return result.
        
        Args:
            input_data: Input data for processing
            
        Returns:
            AgentResult with success status and data
        """
        pass
    
    @abstractmethod
    def get_capabilities(self) -> List[str]:
        """
        Get list of agent capabilities.
        
        Returns:
            List of capability descriptions
        """
        pass
    
    async def send_message(self, recipient: str, content: Any, message_type: str = "query") -> None:
        """
        Send message to another agent.
        
        Args:
            recipient: Recipient agent name
            content: Message content
            message_type: Type of message
        """
        message = AgentMessage(
            sender=self.name,
            recipient=recipient,
            content=content,
            message_type=message_type
        )
        self.conversation_history.append(message)
        self.logger.debug(f"Sent {message_type} to {recipient}")
    
    def get_status(self) -> Dict[str, Any]:
        """
        Get current agent status.
        
        Returns:
            Status dictionary
        """
        return {
            "name": self.name,
            "role": self.role.value,
            "status": self.status.value,
            "executions": self.execution_count,
            "messages": len(self.conversation_history)
        }
    
    def _update_status(self, status: AgentStatus) -> None:
        """Update agent status."""
        self.status = status
        self.logger.debug(f"Status updated to: {status.value}")
    
    def _create_success_result(self, data: Any, confidence: float = 0.0, 
                              metadata: Optional[Dict] = None) -> AgentResult:
        """Create successful result."""
        return AgentResult(
            success=True,
            data=data,
            confidence=confidence,
            metadata=metadata or {}
        )
    
    def _create_error_result(self, error: str, metadata: Optional[Dict] = None) -> AgentResult:
        """Create error result."""
        self.logger.error(f"Agent error: {error}")
        return AgentResult(
            success=False,
            data=None,
            error=error,
            metadata=metadata or {}
        )
    
    async def execute(self, input_data: Dict[str, Any]) -> AgentResult:
        """
        Execute agent with error handling and logging.
        
        Args:
            input_data: Input data
            
        Returns:
            AgentResult
        """
        try:
            self._update_status(AgentStatus.EXECUTING)
            self.execution_count += 1
            
            self.logger.info(f"Executing {self.name} (#{self.execution_count})")
            
            result = await self.process(input_data)
            
            self._update_status(AgentStatus.COMPLETED if result.success else AgentStatus.FAILED)
            
            return result
            
        except Exception as e:
            self._update_status(AgentStatus.FAILED)
            return self._create_error_result(f"Execution failed: {str(e)}")
    
    def reset(self) -> None:
        """Reset agent state."""
        self.status = AgentStatus.IDLE
        self.conversation_history = []
        self.logger.info(f"Agent {self.name} reset")
    
    def __repr__(self) -> str:
        return f"<{self.__class__.__name__}(name={self.name}, role={self.role.value}, status={self.status.value})>"

