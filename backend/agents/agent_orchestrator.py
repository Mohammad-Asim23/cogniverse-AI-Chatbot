"""
Agent Orchestrator for Cogniverse v2.0
Coordinates tool calling, query processing, and response generation.
"""

from typing import Dict, Any, List, Optional
import logging
import json
import re

logger = logging.getLogger(__name__)


class AgentOrchestrator:
    """
    Main orchestrator for Cogniverse v2.0 agents.
    Handles:
    - Tool selection and execution
    - Query analysis and routing
    - Response synthesis
    """
    
    def __init__(
        self,
        llm_service,
        tool_registry,
        retrieval_service,
        graph_service,
        memory_service
    ):
        self.llm_service = llm_service
        self.tool_registry = tool_registry
        self.retrieval_service = retrieval_service
        self.graph_service = graph_service
        self.memory_service = memory_service
    
    async def process_with_tools(
        self,
        query: str,
        role: str,
        available_tools: List[str],
        model: str = "gemini-2.5-flash",
        user_id: str = "default",
        session_id: str = "default"
    ) -> Dict[str, Any]:
        """
        Process query with tool calling capability.
        Returns enhanced response with tool results.
        """
        try:
            # Step 1: Determine if tools are needed
            needs_tools, selected_tools = await self._analyze_query_for_tools(
                query, available_tools
            )
            
            tool_results = []
            
            # Step 2: Execute tools if needed
            if needs_tools and selected_tools:
                logger.info(f"Executing tools: {selected_tools}")
                tool_results = await self._execute_tools(query, selected_tools)
            
            # Step 3: Retrieve from vector DB
            vector_results = await self._retrieve_context(query)
            
            # Step 4: Query graph if connected
            graph_results = await self._query_graph(query)
            
            # Step 5: Build enhanced context
            context = self._build_enhanced_context(
                query=query,
                tool_results=tool_results,
                vector_results=vector_results,
                graph_results=graph_results,
                role=role
            )
            
            # Step 6: Generate final answer
            answer = await self.llm_service.generate_answer(
                context=context,
                query=query,
                model=model
            )
            
            # Step 7: Store in memory
            await self.memory_service.store_interaction(
                user_id=user_id,
                session_id=session_id,
                query=query,
                answer=answer,
                meta_data={
                    "role": role,
                    "model": model,
                    "tools_used": selected_tools,
                    "tool_results_count": len(tool_results)
                }
            )
            
            # Step 8: Return comprehensive result
            return {
                "answer": answer,
                "tools_used": selected_tools,
                "tool_results": tool_results,
                "sources": self._format_sources(vector_results, tool_results),
                "reasoning": {
                    "tools_called": len(selected_tools),
                    "vector_results": len(vector_results),
                    "graph_results": len(graph_results)
                }
            }
            
        except Exception as e:
            logger.error(f"Agent orchestration failed: {str(e)}")
            return {
                "answer": "I apologize, but I encountered an error processing your request.",
                "tools_used": [],
                "tool_results": [],
                "sources": [],
                "error": str(e)
            }
    
    async def _analyze_query_for_tools(
        self,
        query: str,
        available_tools: List[str]
    ) -> tuple[bool, List[str]]:
        """
        Analyze query to determine which tools to use.
        Returns (needs_tools, selected_tools).
        """
        # Simple heuristic-based tool selection
        query_lower = query.lower()
        selected = []
        
        # Web search keywords
        if any(word in query_lower for word in ['current', 'latest', 'recent', 'news', 'today', 'now', 'search']):
            if 'web_search' in available_tools:
                selected.append('web_search')
        
        # Medical/health keywords
        if any(word in query_lower for word in ['medical', 'health', 'disease', 'drug', 'treatment', 'symptoms', 'medicine']):
            if 'pubmed_search' in available_tools:
                selected.append('pubmed_search')
        
        # Research/academic keywords
        if any(word in query_lower for word in ['research', 'paper', 'study', 'scientific', 'arxiv', 'academic']):
            if 'arxiv_search' in available_tools:
                selected.append('arxiv_search')
        
        # Programming keywords
        if any(word in query_lower for word in ['code', 'programming', 'error', 'debug', 'function', 'algorithm', 'python', 'javascript']):
            if 'stackoverflow_search' in available_tools:
                selected.append('stackoverflow_search')
        
        # Calculation keywords
        if any(word in query_lower for word in ['calculate', 'compute', 'math', 'sum', 'multiply', 'divide', 'sqrt']):
            if 'calculator' in available_tools:
                selected.append('calculator')
        
        # Wikipedia for general knowledge
        if any(word in query_lower for word in ['what is', 'who is', 'explain', 'definition', 'history of']):
            if 'wikipedia' in available_tools and 'web_search' not in selected:
                selected.append('wikipedia')
        
        needs_tools = len(selected) > 0
        
        # Limit to top 2 tools for efficiency
        return needs_tools, selected[:2]
    
    async def _execute_tools(
        self,
        query: str,
        tool_names: List[str]
    ) -> List[Dict[str, Any]]:
        """Execute selected tools and return results."""
        results = []
        
        for tool_name in tool_names:
            try:
                # Prepare parameters based on tool
                params = {"query": query}
                
                if tool_name == "calculator":
                    # Extract mathematical expression
                    params = {"expression": self._extract_math_expression(query)}
                
                # Execute tool
                result = await self.tool_registry.execute_tool(tool_name, params)
                
                if result.success:
                    results.append({
                        "tool": tool_name,
                        "success": True,
                        "data": result.data,
                        "metadata": result.metadata
                    })
                else:
                    logger.warning(f"Tool {tool_name} failed: {result.error}")
                    results.append({
                        "tool": tool_name,
                        "success": False,
                        "error": result.error
                    })
                    
            except Exception as e:
                logger.error(f"Error executing tool {tool_name}: {str(e)}")
                results.append({
                    "tool": tool_name,
                    "success": False,
                    "error": str(e)
                })
        
        return results
    
    async def _retrieve_context(self, query: str) -> List[Dict]:
        """Retrieve relevant documents from vector DB."""
        try:
            results = await self.retrieval_service.retrieve(query, top_k=3)
            return results
        except Exception as e:
            logger.warning(f"Vector retrieval failed: {str(e)}")
            return []
    
    async def _query_graph(self, query: str) -> List[Dict]:
        """Query graph database for related entities."""
        try:
            if self.graph_service.is_connected():
                # Extract keywords from query
                keywords = query.lower().split()[:5]  # First 5 words
                
                # Simple search for related entities
                results = []
                for keyword in keywords:
                    entities = await self.graph_service.search_entities(
                        properties={"name": keyword}
                    )
                    results.extend(entities[:2])  # Top 2 per keyword
                
                return results[:5]  # Limit to 5 total
            return []
        except Exception as e:
            logger.warning(f"Graph query failed: {str(e)}")
            return []
    
    def _build_enhanced_context(
        self,
        query: str,
        tool_results: List[Dict],
        vector_results: List[Dict],
        graph_results: List[Dict],
        role: str
    ) -> str:
        """Build comprehensive context from all sources."""
        context_parts = []
        
        # Add tool results
        if tool_results:
            context_parts.append("--- Tool Results ---")
            for result in tool_results:
                if result["success"]:
                    tool_name = result["tool"]
                    data = result["data"]
                    context_parts.append(f"\n[{tool_name}]")
                    context_parts.append(self._format_tool_data(tool_name, data))
        
        # Add vector results
        if vector_results:
            context_parts.append("\n--- Retrieved Documents ---")
            for doc in vector_results[:2]:  # Top 2
                content = doc.get("content", "")[:300]  # Limit length
                context_parts.append(f"\n{content}...")
        
        # Add graph results
        if graph_results:
            context_parts.append("\n--- Related Concepts ---")
            for entity in graph_results:
                name = entity.get("name", "Unknown")
                context_parts.append(f"- {name}")
        
        # Add instruction
        context_parts.append(f"\n--- Instructions ---")
        context_parts.append(f"Role: {role}")
        context_parts.append("Use the information above to provide a comprehensive answer.")
        context_parts.append("If tools were used, mention them in your response.")
        
        return "\n".join(context_parts)
    
    def _format_tool_data(self, tool_name: str, data: Any) -> str:
        """Format tool data for context."""
        try:
            if tool_name == "calculator":
                return f"Result: {data.get('result', 'N/A')}"
            
            elif tool_name in ["web_search", "wikipedia"]:
                if "results" in data:
                    results = data["results"][:2]  # Top 2
                    formatted = []
                    for r in results:
                        title = r.get("title", "")
                        snippet = r.get("snippet", "")[:200]
                        formatted.append(f"{title}: {snippet}")
                    return "\n".join(formatted)
                elif "summary" in data:
                    return data["summary"][:300]
            
            elif tool_name in ["pubmed_search", "arxiv_search"]:
                if "papers" in data:
                    papers = data["papers"][:2]  # Top 2
                    formatted = []
                    for p in papers:
                        title = p.get("title", "")
                        abstract = p.get("abstract", "")[:200]
                        formatted.append(f"{title}: {abstract}")
                    return "\n".join(formatted)
            
            elif tool_name == "stackoverflow_search":
                if "results" in data:
                    results = data["results"][:2]
                    formatted = []
                    for r in results:
                        title = r.get("title", "")
                        formatted.append(f"Q: {title}")
                    return "\n".join(formatted)
            
            # Fallback
            return str(data)[:300]
            
        except Exception as e:
            logger.error(f"Error formatting tool data: {str(e)}")
            return "Data available but formatting failed"
    
    def _format_sources(self, vector_results: List[Dict], tool_results: List[Dict]) -> List[Dict]:
        """Format sources for response."""
        sources = []
        
        # Add vector sources
        for doc in vector_results[:2]:
            sources.append({
                "type": "document",
                "title": doc.get("document_name", "Document"),
                "content": doc.get("content", "")[:150]
            })
        
        # Add tool sources
        for result in tool_results:
            if result["success"]:
                sources.append({
                    "type": "tool",
                    "tool": result["tool"],
                    "data_summary": str(result["data"])[:150]
                })
        
        return sources
    
    def _extract_math_expression(self, query: str) -> str:
        """Extract mathematical expression from query."""
        # Remove common words
        query = query.lower()
        for word in ['calculate', 'compute', 'what is', 'find']:
            query = query.replace(word, '')
        
        # Extract numbers and operators
        match = re.search(r'[\d\s+\-*/()\.sqrt]+', query)
        if match:
            return match.group().strip()
        
        return query.strip()

