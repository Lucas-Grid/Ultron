"""
Observability — LangSmith integration with local fallback
"""

import os
import time
import uuid
from contextlib import contextmanager
from typing import Optional, Dict, Any
from dataclasses import dataclass, field
from datetime import datetime

from langsmith import Client as LangSmithClient
from langsmith.run_trees import RunTree

from ..core.config import settings


@dataclass
class TraceEvent:
    name: str
    start_time: float
    end_time: Optional[float] = None
    inputs: Dict[str, Any] = field(default_factory=dict)
    outputs: Dict[str, Any] = field(default_factory=dict)
    metadata: Dict[str, Any] = field(default_factory=dict)
    error: Optional[str] = None
    tags: list = field(default_factory=list)


class Tracer:
    """Unified tracing for LangSmith and local"""
    
    def __init__(self):
        self.langsmith_client: Optional[LangSmithClient] = None
        self.local_traces: list[TraceEvent] = []
        self._current_run: Optional[RunTree] = None
        self._enabled = settings.enable_tracing
        
        if self._enabled and settings.langsmith_api_key:
            try:
                self.langsmith_client = LangSmithClient(
                    api_key=settings.langsmith_api_key,
                    api_url=settings.langsmith_endpoint,
                )
            except Exception:
                self.langsmith_client = None
    
    @contextmanager
    def trace(self, name: str, inputs: Dict = None, tags: list = None, metadata: Dict = None):
        """Context manager for tracing an operation"""
        event = TraceEvent(
            name=name,
            start_time=time.time(),
            inputs=inputs or {},
            tags=tags or [],
            metadata=metadata or {},
        )
        
        run_tree = None
        if self.langsmith_client:
            run_tree = RunTree(
                name=name,
                inputs=inputs or {},
                tags=tags or [],
                metadata=metadata or {},
                project_name=settings.langsmith_project,
            )
            run_tree.post()
        
        try:
            yield event
            event.outputs = {"status": "success"}
        except Exception as e:
            event.error = str(e)
            event.outputs = {"status": "error", "error": str(e)}
            if run_tree:
                run_tree.end(error=str(e))
            raise
        finally:
            event.end_time = time.time()
            if run_tree:
                run_tree.end(outputs=event.outputs)
                run_tree.post()
            self.local_traces.append(event)
    
    def get_traces(self) -> list[TraceEvent]:
        return self.local_traces
    
    def clear(self):
        self.local_traces.clear()


# Global tracer
_tracer: Optional[Tracer] = None


def init_tracing() -> Tracer:
    global _tracer
    _tracer = Tracer()
    return _tracer


def get_tracer() -> Optional[Tracer]:
    return _tracer


def trace_agent_step(step_name: str, iteration: int):
    """Convenience decorator for agent steps"""
    tracer = get_tracer()
    if tracer:
        return tracer.trace(f"agent.{step_name}", metadata={"iteration": iteration})
    return _null_context()


class _null_context:
    def __enter__(self): return None
    def __exit__(self, *args): pass