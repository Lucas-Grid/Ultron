"""
Pydantic Output Schemas — Enforced structured output for safety
"""

from typing import List, Optional, Dict, Any, Literal
from pydantic import BaseModel, Field
from enum import Enum


class ResponseType(str, Enum):
    CODE_CHANGES = "code_changes"
    ANSWER = "answer"
    ERROR = "error"
    PLAN = "plan"


class CodeChange(BaseModel):
    """Single file change with unified diff"""
    file_path: str = Field(..., description="Relative path to file")
    diff: str = Field(..., description="Unified diff format")
    description: str = Field(..., description="Human-readable description")
    language: Optional[str] = Field(default=None, description="Programming language")


class ToolCall(BaseModel):
    """Tool invocation record"""
    tool: str
    args: Dict[str, Any]
    result: str
    success: bool


class AgentResponse(BaseModel):
    """Standardized agent response"""
    response_type: ResponseType
    summary: str = Field(..., description="Brief human-readable summary")
    changes: List[CodeChange] = Field(default_factory=list)
    commands_run: List[str] = Field(default_factory=list)
    tests_run: List[str] = Field(default_factory=list)
    tool_calls: List[ToolCall] = Field(default_factory=list)
    next_steps: List[str] = Field(default_factory=list)
    metadata: Dict[str, Any] = Field(default_factory=dict)


class PlanStep(BaseModel):
    step: int
    description: str
    tool: Optional[str] = None
    expected_outcome: str


class PlanResponse(BaseModel):
    response_type: Literal[ResponseType.PLAN] = ResponseType.PLAN
    summary: str
    steps: List[PlanStep]
    estimated_turns: int
    required_tools: List[str]
    risk_level: Literal["low", "medium", "high"]


# Output parser utilities
def create_code_changes_response(
    summary: str,
    changes: List[CodeChange],
    commands: List[str] = None,
    tests: List[str] = None,
    next_steps: List[str] = None,
) -> AgentResponse:
    return AgentResponse(
        response_type=ResponseType.CODE_CHANGES,
        summary=summary,
        changes=changes,
        commands_run=commands or [],
        tests_run=tests or [],
        next_steps=next_steps or [],
    )


def create_answer_response(summary: str, next_steps: List[str] = None) -> AgentResponse:
    return AgentResponse(
        response_type=ResponseType.ANSWER,
        summary=summary,
        next_steps=next_steps or [],
    )


def create_error_response(summary: str, next_steps: List[str] = None) -> AgentResponse:
    return AgentResponse(
        response_type=ResponseType.ERROR,
        summary=summary,
        next_steps=next_steps or ["Check logs", "Simplify request", "Try different approach"],
    )