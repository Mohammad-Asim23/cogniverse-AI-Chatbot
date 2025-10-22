"""
Utility Tools for Cogniverse v2.0
Calculator, text processing, and other utilities.
"""

from .base_tool import BaseTool, ToolResult, ToolCategory
from typing import Dict, Any
import logging
import re

logger = logging.getLogger(__name__)


class CalculatorTool(BaseTool):
    """
    Safe mathematical calculator (free, no dependencies).
    """
    
    def _get_name(self) -> str:
        return "calculator"
    
    def _get_description(self) -> str:
        return "Perform mathematical calculations. Supports basic arithmetic, powers, roots, and common math functions. Input should be a valid mathematical expression."
    
    def _get_category(self) -> ToolCategory:
        return ToolCategory.CALCULATION
    
    def _get_parameters(self) -> Dict[str, Any]:
        return {
            "expression": {
                "type": "string",
                "description": "Mathematical expression to evaluate (e.g., '2 + 2', 'sqrt(16)', '5**2')",
                "required": True
            }
        }
    
    async def execute(self, expression: str) -> ToolResult:
        """Execute mathematical calculation."""
        try:
            import math
            import ast
            import operator
            
            # Safe evaluation - only allow specific operations
            allowed_operators = {
                ast.Add: operator.add,
                ast.Sub: operator.sub,
                ast.Mult: operator.mul,
                ast.Div: operator.truediv,
                ast.Pow: operator.pow,
                ast.USub: operator.neg,
                ast.UAdd: operator.pos,
                ast.Mod: operator.mod,
                ast.FloorDiv: operator.floordiv
            }
            
            # Safe functions
            allowed_functions = {
                'sqrt': math.sqrt,
                'abs': abs,
                'sin': math.sin,
                'cos': math.cos,
                'tan': math.tan,
                'log': math.log,
                'log10': math.log10,
                'exp': math.exp,
                'floor': math.floor,
                'ceil': math.ceil,
                'round': round,
                'pi': math.pi,
                'e': math.e
            }
            
            def eval_node(node):
                if isinstance(node, ast.Num):
                    return node.n
                elif isinstance(node, ast.BinOp):
                    left = eval_node(node.left)
                    right = eval_node(node.right)
                    op = allowed_operators.get(type(node.op))
                    if op is None:
                        raise ValueError(f"Operator {type(node.op).__name__} not allowed")
                    return op(left, right)
                elif isinstance(node, ast.UnaryOp):
                    operand = eval_node(node.operand)
                    op = allowed_operators.get(type(node.op))
                    if op is None:
                        raise ValueError(f"Operator {type(node.op).__name__} not allowed")
                    return op(operand)
                elif isinstance(node, ast.Call):
                    func_name = node.func.id if isinstance(node.func, ast.Name) else None
                    if func_name not in allowed_functions:
                        raise ValueError(f"Function {func_name} not allowed")
                    args = [eval_node(arg) for arg in node.args]
                    return allowed_functions[func_name](*args)
                elif isinstance(node, ast.Name):
                    if node.id in allowed_functions:
                        return allowed_functions[node.id]
                    raise ValueError(f"Variable {node.id} not allowed")
                else:
                    raise ValueError(f"Expression type {type(node).__name__} not allowed")
            
            # Parse and evaluate
            tree = ast.parse(expression, mode='eval')
            result = eval_node(tree.body)
            
            return ToolResult(
                success=True,
                data={
                    "expression": expression,
                    "result": result
                },
                metadata={"type": "calculation"}
            )
            
        except SyntaxError as e:
            return ToolResult(
                success=False,
                data=None,
                error=f"Invalid mathematical expression: {str(e)}"
            )
        except Exception as e:
            logger.error(f"Calculator error: {str(e)}")
            return ToolResult(
                success=False,
                data=None,
                error=f"Calculation error: {str(e)}"
            )

