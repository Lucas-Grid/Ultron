"""
LangGraph Multi-Agent Coordination — Specialized agents for complex tasks.
Planner -> Coder -> Reviewer -> Tester -> Documenter

Each role delegates to a ReActAgent with a specialized system prompt.
Uses TypedDict state to avoid Pydantic v1/v2 conflicts.
"""

from typing import Dict, List, Optional, Any, TypedDict
from langgraph.graph import StateGraph, END
from langgraph.checkpoint.memory import MemorySaver

from .react_agent import ReActAgent
from .roles.planner import PlannerAgent
from .roles.coder import CoderAgent
from .roles.reviewer import ReviewerAgent
from .roles.tester import TesterAgent
from .roles.documenter import DocumenterAgent
from ..core.router import TaskComplexity
from ..output.schemas import AgentResponse, CodeChange, ResponseType


class MultiAgentState(TypedDict):
    """LangGraph state for multi-agent workflow (TypedDict avoids Pydantic conflicts)."""
    user_query: str
    task_complexity: TaskComplexity
    plan: Optional[str]
    code_changes: List[CodeChange]
    review_feedback: List[str]
    test_results: Dict[str, Any]
    documentation: Optional[str]
    final_response: Optional[AgentResponse]
    current_agent: str
    iterations: int
    max_iterations: int
    error: Optional[str]
    metadata: Dict[str, Any]


class MultiAgentOrchestrator:
    """
    Orchestrates specialized agents for complex multi-step tasks.
    Each agent has its own toolset and prompt specialization.
    """

    def __init__(self):
        self.planner = PlannerAgent()
        self.coder = CoderAgent()
        self.reviewer = ReviewerAgent()
        self.tester = TesterAgent()
        self.documenter = DocumenterAgent()
        self.graph = self._build_graph()

    def _build_graph(self):
        workflow = StateGraph(MultiAgentState)

        workflow.add_node("planner", self._planner_node)
        workflow.add_node("coder", self._coder_node)
        workflow.add_node("reviewer", self._reviewer_node)
        workflow.add_node("tester", self._tester_node)
        workflow.add_node("documenter", self._documenter_node)
        workflow.add_node("finalize", self._finalize_node)

        workflow.set_entry_point("planner")
        workflow.add_conditional_edges(
            "planner",
            self._route_after_planner,
            {"code": "coder", "error": "finalize"}
        )
        workflow.add_conditional_edges(
            "coder",
            self._route_after_coder,
            {"review": "reviewer", "replan": "planner", "error": "finalize"}
        )
        workflow.add_conditional_edges(
            "reviewer",
            self._route_after_reviewer,
            {"test": "tester", "recode": "coder", "error": "finalize"}
        )
        workflow.add_conditional_edges(
            "tester",
            self._route_after_tester,
            {"document": "documenter", "recode": "coder", "error": "finalize"}
        )
        workflow.add_edge("documenter", "finalize")
        workflow.add_edge("finalize", END)

        return workflow.compile(checkpointer=MemorySaver())

    async def _planner_node(self, state: dict) -> dict:
        state["current_agent"] = "planner"
        state["iterations"] = state.get("iterations", 0) + 1
        try:
            result = await self.planner.plan(state["user_query"], state["task_complexity"])
            state["plan"] = result.plan
            if "metadata" not in state:
                state["metadata"] = {}
            state["metadata"]["plan"] = result.plan
        except Exception as e:
            state["error"] = f"Planner error: {e}"
        return state

    async def _coder_node(self, state: dict) -> dict:
        state["current_agent"] = "coder"
        state["iterations"] = state.get("iterations", 0) + 1
        try:
            result = await self.coder.implement(state.get("plan", ""), state.get("code_changes", []))
            state["code_changes"] = result.changes
        except Exception as e:
            state["error"] = f"Coder error: {e}"
        return state

    async def _reviewer_node(self, state: dict) -> dict:
        state["current_agent"] = "reviewer"
        state["iterations"] = state.get("iterations", 0) + 1
        try:
            result = await self.reviewer.review(state.get("code_changes", []))
            state["review_feedback"] = result.feedback
            if "metadata" not in state:
                state["metadata"] = {}
            state["metadata"]["review"] = result.feedback
        except Exception as e:
            state["error"] = f"Reviewer error: {e}"
        return state

    async def _tester_node(self, state: dict) -> dict:
        state["current_agent"] = "tester"
        state["iterations"] = state.get("iterations", 0) + 1
        try:
            result = await self.tester.test(state.get("code_changes", []))
            state["test_results"] = result.results
        except Exception as e:
            state["error"] = f"Tester error: {e}"
        return state

    async def _documenter_node(self, state: dict) -> dict:
        state["current_agent"] = "documenter"
        state["iterations"] = state.get("iterations", 0) + 1
        try:
            result = await self.documenter.document(state.get("code_changes", []), state.get("test_results", {}))
            state["documentation"] = result.documentation
        except Exception as e:
            state["error"] = f"Documenter error: {e}"
        return state

    async def _finalize_node(self, state: dict) -> dict:
        changes = state.get("code_changes", [])
        agent = state.get("current_agent", "unknown")

        if state.get("error"):
            state["final_response"] = AgentResponse(
                response_type=ResponseType.ERROR,
                summary=f"Error during {agent}: {state['error']}",
                changes=changes,
                commands_run=[],
                tests_run=[],
                next_steps=["Check error", "Simplify task", "Try single-agent mode"],
            )
        else:
            state["final_response"] = AgentResponse(
                response_type=ResponseType.CODE_CHANGES if changes else ResponseType.ANSWER,
                summary=f"Completed {len(changes)} changes across {agent}",
                changes=changes,
                commands_run=state.get("metadata", {}).get("commands_run", []),
                tests_run=state.get("metadata", {}).get("tests_run", []),
                next_steps=state.get("metadata", {}).get("next_steps", []),
            )
        return state

    # Routing functions
    def _route_after_planner(self, state: dict) -> str:
        if state.get("error") or not state.get("plan"):
            return "error"
        return "code"

    def _route_after_coder(self, state: dict) -> str:
        if state.get("error"):
            return "error"
        if state.get("iterations", 0) >= state.get("max_iterations", 20):
            return "error"
        if not state.get("code_changes"):
            return "replan"
        return "review"

    def _route_after_reviewer(self, state: dict) -> str:
        if state.get("error"):
            return "error"
        feedback = state.get("review_feedback", [])
        if feedback and any("critical" in f.lower() for f in feedback):
            return "recode"
        return "test"

    def _route_after_tester(self, state: dict) -> str:
        if state.get("error"):
            return "error"
        results = state.get("test_results", {})
        if results.get("failed", 0) > 0:
            return "recode"
        return "document"

    async def run(self, query: str, complexity: TaskComplexity = TaskComplexity.COMPLEX) -> AgentResponse:
        initial = {
            "user_query": query,
            "task_complexity": complexity,
            "plan": None,
            "code_changes": [],
            "review_feedback": [],
            "test_results": {},
            "documentation": None,
            "final_response": None,
            "current_agent": "",
            "iterations": 0,
            "max_iterations": 20,
            "error": None,
            "metadata": {},
        }
        config = {"configurable": {"thread_id": f"multi_{hash(query)}"}}
        final = await self.graph.ainvoke(initial, config=config)
        return final.get("final_response") or AgentResponse(
            response_type=ResponseType.ERROR,
            summary="No final response produced",
            changes=[],
            commands_run=[],
            tests_run=[],
            next_steps=[],
        )
