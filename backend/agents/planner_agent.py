"""
Planner Agent - Task decomposition and planning.
Week 2: Multi-Agent System
"""

from typing import Dict, Any, List
from agents.base_agent import BaseAgent, AgentRole, AgentResult
from services.llm_service import LLMService
import json
import logging

logger = logging.getLogger(__name__)


class PlannerAgent(BaseAgent):
    """
    Plans and decomposes complex queries into executable steps.
    
    Responsibilities:
    - Analyze user query complexity
    - Break down into subtasks
    - Determine which agents to invoke
    - Create execution plan
    - Identify required tools/resources
    """
    
    def __init__(self, llm_service: LLMService):
        """
        Initialize Planner Agent.
        
        Args:
            llm_service: LLM service for query analysis
        """
        super().__init__(name="PlannerAgent", role=AgentRole.PLANNER)
        self.llm_service = llm_service
    
    def get_capabilities(self) -> List[str]:
        """Get agent capabilities."""
        return [
            "Analyze query complexity",
            "Decompose tasks into steps",
            "Identify required agents",
            "Create execution plans",
            "Determine tool requirements",
            "Optimize task ordering"
        ]
    
    async def process(self, input_data: Dict[str, Any]) -> AgentResult:
        """
        Process query and create execution plan.
        
        Args:
            input_data: Dict with 'query', 'context', 'available_agents', 'available_tools'
            
        Returns:
            AgentResult with execution plan
        """
        query = input_data.get("query", "")
        context = input_data.get("context", {})
        available_agents = input_data.get("available_agents", [])
        available_tools = input_data.get("available_tools", [])
        
        if not query:
            return self._create_error_result("No query provided")
        
        try:
            # Create planning prompt
            plan = await self._create_execution_plan(
                query, context, available_agents, available_tools
            )
            
            # Validate plan
            if not self._validate_plan(plan):
                return self._create_error_result("Invalid execution plan generated")
            
            return self._create_success_result(
                data=plan,
                confidence=plan.get("confidence", 0.8),
                metadata={
                    "steps_count": len(plan.get("steps", [])),
                    "estimated_complexity": plan.get("complexity", "medium")
                }
            )
            
        except Exception as e:
            logger.error(f"Planning failed: {e}")
            return self._create_error_result(f"Planning failed: {str(e)}")
    
    async def _create_execution_plan(
        self, 
        query: str, 
        context: Dict[str, Any],
        available_agents: List[str],
        available_tools: List[str]
    ) -> Dict[str, Any]:
        """
        Create execution plan using LLM.
        
        Args:
            query: User query
            context: Additional context
            available_agents: List of available agent names
            available_tools: List of available tool names
            
        Returns:
            Execution plan dictionary
        """
        planning_prompt = f"""
You are a planning agent. Analyze the user query and create a detailed execution plan.

User Query: {query}

Available Agents:
{', '.join(available_agents)}

Available Tools:
{', '.join(available_tools)}

Context: {json.dumps(context, indent=2)}

Create an execution plan with the following JSON structure:
{{
  "complexity": "simple|medium|complex",
  "confidence": 0.0-1.0,
  "steps": [
    {{
      "step_number": 1,
      "description": "What to do",
      "agent": "Which agent to use",
      "tools": ["Required tools"],
      "depends_on": [],
      "estimated_time": "seconds"
    }}
  ],
  "reasoning": "Why this plan",
  "expected_output": "What user will get"
}}

Provide ONLY the JSON, no other text.
        """
        
        # Generate plan
        response = await self.llm_service.generate_content(
            query=planning_prompt,
            model="gemini-2.5-flash"
        )
        
        # Parse JSON response
        try:
            # Extract JSON from response
            response_text = response.strip()
            if "```json" in response_text:
                response_text = response_text.split("```json")[1].split("```")[0]
            elif "```" in response_text:
                response_text = response_text.split("```")[1].split("```")[0]
            
            plan = json.loads(response_text)
            
            # Add metadata
            plan["original_query"] = query
            plan["agents_available"] = available_agents
            plan["tools_available"] = available_tools
            
            return plan
            
        except json.JSONDecodeError:
            # Fallback: Create simple plan
            logger.warning("Failed to parse LLM JSON, using fallback plan")
            return self._create_fallback_plan(query, available_agents, available_tools)
    
    def _create_fallback_plan(
        self, 
        query: str, 
        available_agents: List[str],
        available_tools: List[str]
    ) -> Dict[str, Any]:
        """
        Create simple fallback plan when LLM parsing fails.
        
        Args:
            query: User query
            available_agents: Available agents
            available_tools: Available tools
            
        Returns:
            Simple execution plan
        """
        return {
            "complexity": "medium",
            "confidence": 0.6,
            "steps": [
                {
                    "step_number": 1,
                    "description": "Retrieve relevant information",
                    "agent": "RetrieverAgent",
                    "tools": [],
                    "depends_on": [],
                    "estimated_time": "2-3"
                },
                {
                    "step_number": 2,
                    "description": "Reason over retrieved information",
                    "agent": "ReasonerAgent",
                    "tools": [],
                    "depends_on": [1],
                    "estimated_time": "3-5"
                },
                {
                    "step_number": 3,
                    "description": "Evaluate response quality",
                    "agent": "CriticAgent",
                    "tools": [],
                    "depends_on": [2],
                    "estimated_time": "1-2"
                }
            ],
            "reasoning": "Fallback plan: retrieve, reason, evaluate",
            "expected_output": "Answer based on available knowledge",
            "original_query": query,
            "agents_available": available_agents,
            "tools_available": available_tools
        }
    
    def _validate_plan(self, plan: Dict[str, Any]) -> bool:
        """
        Validate execution plan structure.
        
        Args:
            plan: Execution plan to validate
            
        Returns:
            True if valid, False otherwise
        """
        required_fields = ["complexity", "steps"]
        
        if not all(field in plan for field in required_fields):
            logger.error("Plan missing required fields")
            return False
        
        if not isinstance(plan["steps"], list) or len(plan["steps"]) == 0:
            logger.error("Plan has no steps")
            return False
        
        for step in plan["steps"]:
            if not isinstance(step, dict) or "step_number" not in step:
                logger.error(f"Invalid step: {step}")
                return False
        
        return True
    
    async def optimize_plan(self, plan: Dict[str, Any]) -> Dict[str, Any]:
        """
        Optimize execution plan for efficiency.
        
        Args:
            plan: Original execution plan
            
        Returns:
            Optimized plan
        """
        # TODO: Implement plan optimization
        # - Identify parallel steps
        # - Reorder for efficiency
        # - Remove redundant steps
        
        return plan

