"""
Core ReAct Agent — The heart of Ultron.
Combines: Reasoning + Acting + Structured Output + Tool Use
"""

import json
import asyncio
from typing import Any, AsyncIterator, Dict, List, Optional, Union
from langchain_core.messages import (
    AIMessage, HumanMessage, SystemMessage, ToolMessage, BaseMessage
)
from langchain_core.tools import BaseTool
from langchain_core.runnables import RunnableConfig
from langgraph.graph import StateGraph, END
from langgraph.checkpoint.memory import MemorySaver
from pydantic import BaseModel, Field

from ..core.providers import ModelSpec, ModelCapability, provider_registry
from ..core.router import model_router, RoutingContext, TaskComplexity
from ..tools.registry import tool_registry
# Import tools package to trigger registration of all tools
from ..tools import *  # noqa: F401, F403
from ..memory.short_term import ShortTermMemory
from ..memory.long_term import LongTermMemory
from ..output.schemas import AgentResponse, CodeChange, ToolCall, ResponseType
from ..output.parser import parse_structured_output
from ..observability.tracer import trace_agent_step
from ..utils.validation import validate_tool_call
from typing import TypedDict, Annotated, List, Dict, Any, Optional
from langchain_core.messages import BaseMessage
from langgraph.graph import StateGraph, END
from langgraph.checkpoint.memory import MemorySaver
from pydantic import BaseModel, Field


# Use TypedDict for LangGraph state - avoids Pydantic v2 validation issues with LangChain v1 BaseMessage
class AgentState(TypedDict):
    """LangGraph state for the ReAct loop"""
    messages: List[BaseMessage]
    user_query: str
    task_complexity: TaskComplexity
    current_model: Optional[ModelSpec]
    iterations: int
    max_iterations: int
    structured_output: Optional[AgentResponse]
    tool_results: List[Dict[str, Any]]
    error: Optional[str]
    metadata: Dict[str, Any]
    _pending_action: Optional[Dict[str, Any]]


class ReActAgent:
    """Production-ready ReAct agent with:
    - Dynamic model routing per task
    - Structured output enforcement
    - Tool call validation
    - Iteration limits
    - Error recovery
    - Observability integration
    """
    
    def __init__(
        self,
        system_prompt: Optional[str] = None,
        max_iterations: int = 10,
        enable_multi_agent: bool = True,
        forced_model: Optional[ModelSpec] = None,
    ):
        self.system_prompt = system_prompt or self._default_system_prompt()
        self.max_iterations = max_iterations
        self.enable_multi_agent = enable_multi_agent
        self.memory = ShortTermMemory()
        self.long_term_memory = LongTermMemory()
        self.tools = tool_registry.get_all_tools()
        self._forced_model = forced_model
        self._graph = self._build_graph()
    
    def _default_system_prompt(self) -> str:
        return """You are Ultron, an elite AI coding agent combining deep code understanding with autonomous tool execution.

CORE PRINCIPLES:
1. **Reason First** — Analyze the task, retrieve context, plan your approach
2. **Act Precisely** — Use tools deliberately, one at a time, observe results
3. **Verify Always** — Run tests, lint, check diffs before finalizing
4. **Output Structured** — Emit JSON matching the required schema exactly

TOOL USE PROTOCOL (text-based ReAct):
Each turn, you MUST output ONE of these two formats:

FORMAT 1 - Call a tool:
THOUGHT: <your reasoning about what to do next>
ACTION: <tool_name>
ACTION_INPUT: <JSON object with tool arguments>

FORMAT 2 - Give final answer (when task is complete):
THOUGHT: <your reasoning about why the task is complete>
FINAL ANSWER:
{{
  "response_type": "code_changes" | "answer" | "error",
  "summary": "Brief human-readable summary",
  "changes": [
    {{"file_path": "path/to/file", "diff": "unified diff content", "description": "what changed"}}
  ],
  "commands_run": ["list", "of", "commands", "executed"],
  "tests_run": ["pytest", "commands"],
  "next_steps": ["optional", "follow-up", "actions"]
}}

AVAILABLE TOOLS: {tool_descriptions}

RULES:
- Use TOOL NAMES exactly as listed above
- ACTION_INPUT must be valid JSON
- Always use THOUGHT before ACTION or FINAL ANSWER
- If a task is simple (e.g., answering a question), go directly to FINAL ANSWER
- Maximum {max_iterations} iterations — be efficient

REMEMBER: You are an autonomous agent. Complete the task fully without asking for permission."""
    
    def _build_graph(self) -> StateGraph:
        """Build the LangGraph ReAct loop"""
        
        workflow = StateGraph(AgentState)
        
        # Nodes
        workflow.add_node("route_model", self._route_model_node)
        workflow.add_node("retrieve_context", self._retrieve_context_node)
        workflow.add_node("reason", self._reason_node)
        workflow.add_node("execute_tool", self._execute_tool_node)
        workflow.add_node("format_output", self._format_output_node)
        workflow.add_node("handle_error", self._handle_error_node)
        
        # Edges
        workflow.set_entry_point("route_model")
        workflow.add_edge("route_model", "retrieve_context")
        workflow.add_edge("retrieve_context", "reason")
        
        # Conditional: reason → execute_tool OR format_output
        workflow.add_conditional_edges(
            "reason",
            self._should_continue,
            {
                "continue": "execute_tool",
                "output": "format_output",
                "error": "handle_error",
            }
        )
        workflow.add_edge("execute_tool", "reason")
        workflow.add_edge("format_output", END)
        workflow.add_edge("handle_error", END)
        
        return workflow.compile(checkpointer=MemorySaver())
    
    async def _route_model_node(self, state: dict) -> dict:
        """Route to optimal model for this task.
        
        If _forced_model is set (e.g., by role agents), use it directly.
        Otherwise, use the model router to pick the best model.
        """
        # Suppress the "unknown type" warning from langchain-nvidia for models not in their catalog
        import warnings as _warnings
        _warnings.filterwarnings("ignore", message="Found.*in available_models.*unknown type")
        
        if self._forced_model:
            state["current_model"] = self._forced_model
            state["metadata"]["routing"] = {
                "model": self._forced_model.display_name,
                "provider": self._forced_model.provider.value,
                "reasoning": "forced by role agent",
                "estimated_cost": 0.0,
            }
            return state

        context = RoutingContext(
            task_complexity=state["task_complexity"],
            required_capabilities=[ModelCapability.TOOL_USE, ModelCapability.STRUCTURED_OUTPUT],
            estimated_tokens=self._estimate_tokens(state["messages"]),
        )
        decision = model_router.route(context)
        
        state["current_model"] = decision.model_spec
        state["metadata"]["routing"] = {
            "model": decision.model_spec.display_name,
            "provider": decision.provider_type.value,
            "reasoning": decision.reasoning,
            "estimated_cost": decision.estimated_cost,
        }
        return state
    
    async def _retrieve_context_node(self, state: dict) -> dict:
        """Retrieve relevant codebase context using RAG"""
        if not state["user_query"]:
            return state
        
        retrieval_tool = tool_registry.get_tool("codebase_retriever")
        if retrieval_tool:
            try:
                result = await retrieval_tool.ainvoke({"query": state["user_query"]})
                context_msg = SystemMessage(
                    content=f"RELEVANT CODEBASE CONTEXT:\n{result}\n---\n"
                )
                state["messages"].insert(1, context_msg)  # After system prompt
            except Exception as e:
                state["metadata"]["retrieval_error"] = str(e)
        
        return state
    
    async def _reason_node(self, state: dict) -> dict:
        """LLM reasoning step — decides next action.
        
        Uses text-based ReAct protocol for NIM models that don't support
        native function calling. The LLM outputs:
        THOUGHT: <reasoning>
        ACTION: <tool_name>
        ACTION_INPUT: <json args>
        OR
        THOUGHT: <reasoning>
        FINAL ANSWER: <json structured output>
        """
        if state["iterations"] >= state["max_iterations"]:
            state["error"] = f"Max iterations ({state['max_iterations']}) exceeded"
            return state
        
        # Build prompt with system prompt + conversation
        messages = [SystemMessage(content=self.system_prompt.format(
            tool_descriptions=self._get_tool_descriptions(),
            max_iterations=state["max_iterations"],
        ))] + state["messages"]
        
        # Get model
        provider = provider_registry.get_provider(state["current_model"].provider)
        llm = provider.create_chat_model(state["current_model"])
        
        # Try native tool binding if supported, otherwise use text-based ReAct
        try:
            if state["current_model"].supports_tools:
                llm_with_tools = llm.bind_tools(self.tools)
            else:
                llm_with_tools = llm
        except (NotImplementedError, AttributeError):
            llm_with_tools = llm
        
        # Invoke with retry for rate-limited NIM endpoints
        import asyncio as _asyncio
        
        max_retries = 3
        for attempt in range(max_retries):
            try:
                with trace_agent_step("reason", state["iterations"]):
                    response = await llm_with_tools.ainvoke(messages)
                break
            except Exception as e:
                err_str = str(e)
                is_rate_limit = "503" in err_str or "429" in err_str or "ResourceExhausted" in err_str or "rate" in err_str.lower()
                if is_rate_limit and attempt < max_retries - 1:
                    wait_sec = 2 ** (attempt + 1)  # 2s, 4s, 8s
                    state["metadata"].setdefault("retries", 0)
                    state["metadata"]["retries"] += 1
                    await _asyncio.sleep(wait_sec)
                    continue
                # Non-retryable or out of retries
                state["error"] = f"LLM error: {err_str[:200]}"
                return state
        
        state["messages"].append(response)
        state["iterations"] += 1
        
        # Parse text-based ReAct output if no native tool_calls
        if not hasattr(response, 'tool_calls') or not response.tool_calls:
            parsed = self._parse_react_output(response.content if hasattr(response, 'content') else "")
            if parsed["type"] == "action":
                # Store the parsed action for the execute_tool_node to pick up
                # Don't set tool_calls on the message — NIM API expects matching tool_call_ids
                state["_pending_action"] = parsed
            elif parsed["type"] == "final":
                state["structured_output"] = parse_structured_output(parsed["content"])
        
        # Check for structured output (final response)
        if state["structured_output"] is None and self._is_final_response(response):
            state["structured_output"] = parse_structured_output(response.content)
        
        return state
    
    async def _execute_tool_node(self, state: dict) -> dict:
        """Execute tool calls from the last AI message"""
        last_msg = state["messages"][-1]
        
        # Check for native tool_calls first
        if hasattr(last_msg, 'tool_calls') and last_msg.tool_calls:
            tool_calls = []
            for tc in last_msg.tool_calls:
                if isinstance(tc, dict):
                    tool_calls.append(tc)
                else:
                    tool_calls.append({"name": tc.name, "args": tc.args, "id": getattr(tc, "id", "")})
        elif state.get("_pending_action"):
            # Use text-based ReAct parsed action
            action = state["_pending_action"]
            tool_calls = [{
                "name": action["action"],
                "args": action.get("args", {}),
                "id": f"call_{state['iterations']}",
            }]
            state["_pending_action"] = None  # Clear it
        else:
            return state
        
        for tool_call in tool_calls:
            # Handle both dict and object formats
            if isinstance(tool_call, dict):
                tool_name = tool_call["name"]
                tool_args = tool_call["args"]
                tool_id = tool_call.get("id", f"call_{state['iterations']}")
            else:
                tool_name = tool_call.name
                tool_args = tool_call.args
                tool_id = getattr(tool_call, "id", f"call_{state['iterations']}")
            
            tool = tool_registry.get_tool(tool_name)
            if not tool:
                result = f"Error: Unknown tool '{tool_name}'"
            else:
                try:
                    with trace_agent_step(f"tool:{tool_name}", state["iterations"]):
                        validated_args = validate_tool_call(tool, tool_args)
                        result = await tool.ainvoke(validated_args)
                except Exception as e:
                    result = f"Tool error: {str(e)}"
            
            state["tool_results"].append({
                "tool": tool_name,
                "args": tool_args,
                "result": result,
            })
            
            # Add tool result as a system message (not ToolMessage) since
            # NIM models don't support native function calling
            obs_msg = SystemMessage(
                content=f"OBSERVATION ({tool_name}): {result}"
            )
            state["messages"].append(obs_msg)
        
        return state
    
    async def _format_output_node(self, state: dict) -> dict:
        """Ensure final output is properly structured"""
        if state["structured_output"] is None:
            # Try to parse from last message
            last_msg = state["messages"][-1]
            state["structured_output"] = parse_structured_output(last_msg.content)
        
        if state["structured_output"] is None:
            state["error"] = "Failed to produce structured output"
        
        return state
    
    async def _handle_error_node(self, state: dict) -> dict:
        """Error handling and recovery"""
        state["structured_output"] = AgentResponse(
            response_type="error",
            summary=f"Agent error: {state['error']}",
            changes=[],
            commands_run=[],
            tests_run=[],
            next_steps=["Check logs", "Simplify task", "Try different approach"],
        )
        return state
    
    def _should_continue(self, state: dict) -> str:
        """Decide next step in ReAct loop"""
        if state["error"]:
            return "error"
        if state["structured_output"] is not None:
            return "output"
        if state["iterations"] >= state["max_iterations"]:
            return "error"
        
        # Check for native tool_calls
        last_msg = state["messages"][-1]
        if hasattr(last_msg, 'tool_calls') and last_msg.tool_calls:
            return "continue"
        
        # Check for text-based ReAct action
        if state.get("_pending_action"):
            return "continue"
        
        # If the LLM didn't produce an action or final answer, try to parse
        # This handles cases where the model just returns text without format
        if hasattr(last_msg, 'content') and last_msg.content:
            # On first iteration with no action, try to get final answer
            if state["iterations"] >= 1:
                # Try to extract a final answer from the content
                parsed = self._parse_react_output(last_msg.content)
                if parsed["type"] == "final":
                    state["structured_output"] = parse_structured_output(parsed["content"])
                    return "output"
                # Treat plain text as a final answer
                state["structured_output"] = AgentResponse(
                    response_type=ResponseType.ANSWER,
                    summary=last_msg.content[:500],
                    changes=[],
                    commands_run=[],
                    tests_run=[],
                    next_steps=[],
                )
                return "output"
        
        return "output"
    
    def _is_final_response(self, message: AIMessage) -> bool:
        """Check if message contains structured output"""
        if not message.content:
            return False
        content = message.content.strip()
        return content.startswith('{') and '"response_type"' in content
    
    def _get_tool_descriptions(self) -> str:
        """Generate tool descriptions for the system prompt."""
        lines = []
        for t in self.tools:
            params = ", ".join(
                f"{name}: {schema.get('type', 'string')}"
                for name, schema in t.param_schema.items()
            )
            lines.append(f"- {t.name}({params}): {t.description}")
        return "\n".join(lines) if lines else "No tools available"
    
    def _parse_react_output(self, content: str) -> dict:
        """Parse text-based ReAct output (THOUGHT/ACTION/FINAL ANSWER).
        
        Returns dict with:
        - type: "action" | "final" | "none"
        - action: tool name (if type="action")
        - args: dict of tool args (if type="action")
        - content: final answer content (if type="final")
        """
        if not content:
            return {"type": "none"}
        
        content_upper = content.upper()
        
        # Check for FINAL ANSWER
        if "FINAL ANSWER:" in content_upper:
            idx = content_upper.index("FINAL ANSWER:")
            final_content = content[idx + len("FINAL ANSWER:"):].strip()
            return {"type": "final", "content": final_content}
        
        # Check for structured JSON output directly
        if content.strip().startswith("{") and '"response_type"' in content:
            return {"type": "final", "content": content.strip()}
        
        # Check for ACTION
        if "ACTION:" in content_upper:
            idx = content_upper.index("ACTION:")
            after_action = content[idx + len("ACTION:"):].strip()
            lines = after_action.split("\n")
            action_name = lines[0].strip()
            
            # Parse ACTION_INPUT if present
            args = {}
            if "ACTION_INPUT:" in content_upper:
                input_idx = content_upper.index("ACTION_INPUT:")
                input_text = content[input_idx + len("ACTION_INPUT:"):].strip()
                try:
                    args = json.loads(input_text)
                except (json.JSONDecodeError, ValueError):
                    args = {"input": input_text.strip()}
            
            return {"type": "action", "action": action_name, "args": args}
        
        return {"type": "none"}
    
    def _estimate_tokens(self, messages: List[BaseMessage]) -> int:
        total = sum(len(m.content) for m in messages if hasattr(m, 'content'))
        return total // 4
    
    async def run(
        self,
        query: str,
        task_complexity: TaskComplexity = TaskComplexity.MODERATE,
        session_id: str = "default",
    ) -> AgentResponse:
        """Main entry point — runs the full ReAct loop"""
        
        # Use TypedDict constructor with keyword arguments
        initial_state = {
            "messages": [HumanMessage(content=query)],
            "user_query": query,
            "task_complexity": task_complexity,
            "max_iterations": self.max_iterations,
            "iterations": 0,
            "current_model": None,
            "structured_output": None,
            "tool_results": [],
            "error": None,
            "metadata": {},
            "_pending_action": None,
        }
        
        config = RunnableConfig(configurable={"thread_id": session_id})
        
        final_state = await self._graph.ainvoke(initial_state, config=config)
        
        # Save to long-term memory
        await self.long_term_memory.save_session(session_id, final_state)
        
        return final_state.get("structured_output") or AgentResponse(
            response_type="error",
            summary="No structured output produced",
            changes=[],
            commands_run=[],
            tests_run=[],
            next_steps=[],
        )
    
    async def stream(
        self,
        query: str,
        task_complexity: TaskComplexity = TaskComplexity.MODERATE,
        session_id: str = "default",
    ) -> AsyncIterator[Dict[str, Any]]:
        """Stream intermediate steps for real-time UI"""
        
        # Use plain dict for initial state - LangGraph will handle TypedDict conversion
        initial_state = {
            "messages": [HumanMessage(content=query)],
            "user_query": query,
            "task_complexity": task_complexity,
            "max_iterations": self.max_iterations,
            "iterations": 0,
            "current_model": None,
            "structured_output": None,
            "tool_results": [],
            "error": None,
            "metadata": {},
            "_pending_action": None,
        }
        
        config = RunnableConfig(configurable={"thread_id": session_id})
        
        async for chunk in self._graph.astream(initial_state, config=config):
            yield chunk