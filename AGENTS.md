# Ultron Development Guidelines

## Stack
- **Python**: 3.11–3.12 (NOT 3.13+ — Pydantic/langchain conflicts)
- **Primary LLM**: NVIDIA NIM (`nvidia/nemotron-3-ultra-550b-a55b`)
- **LangChain**: 0.2.x (NOT 0.3.x — dependency conflicts)
- **LangGraph**: 0.2.x
- **Vector Store**: FAISS (NOT ChromaDB — import issues on Windows)
- **CLI**: Click + Rich

## Architecture

### Core Components
- `src/ultron/agents/react_agent.py` — Main ReAct loop with text-based protocol
- `src/ultron/agents/multi_agent.py` — Multi-agent orchestrator (planner→coder→reviewer→tester→documenter)
- `src/ultron/core/router.py` — Model routing based on task complexity
- `src/ultron/tools/registry.py` — Custom `SimpleTool` (avoids Pydantic v1/v2 conflicts)
- `src/ultron/retrieval/indexer.py` — FAISS + LlamaIndex codebase indexing

### Key Patterns

**Text-based ReAct Protocol** (NIM doesn't support `bind_tools()`):
```python
# LLM outputs:
THOUGHT: I need to list files
ACTION: shell
ACTION_INPUT: {"command": "ls -la"}

# Parse with _parse_react_output()
```

**TypedDict State** (avoids Pydantic BaseMessage conflicts):
```python
class AgentState(TypedDict):
    messages: List[BaseMessage]
    user_query: str
    # ...
```

**Model Routing** (each role gets optimal model):
```python
routing_ctx = RoutingContext(
    task_complexity=TaskComplexity.COMPLEX,
    required_capabilities=[ModelCapability.CODE, ModelCapability.TOOL_USE],
)
decision = model_router.route(routing_ctx)
agent = ReActAgent(forced_model=decision.model_spec)
```

**Retry Logic** (NIM rate limits):
```python
for attempt in range(3):
    try:
        response = await llm.ainvoke(messages)
        break
    except Exception as e:
        if "503" in str(e) or "429" in str(e):
            await asyncio.sleep(2 ** (attempt + 1))
```

## Common Tasks

### Adding a New Tool
```python
# src/ultron/tools/my_tool.py
from ..tools.registry import tool

@tool(
    name="my_tool",
    description="Does something useful",
    category="custom",
    dangerous=False,
)
async def my_tool(arg1: str, arg2: int = 10) -> str:
    """Docstring becomes tool description."""
    return "result"
```

Then import in `src/ultron/tools/__init__.py` to trigger registration.

### Adding a New Provider
```python
# src/ultron/core/providers_custom.py
from langchain_whatever import ChatWhatever
from .providers import ProviderType, ModelSpec, ModelCapability

class CustomProvider:
    provider_type = ProviderType.CUSTOM
    
    def create_chat_model(self, model: ModelSpec):
        return ChatWhatever(model=model.model_id, api_key=os.getenv("CUSTOM_API_KEY"))
```

Register in `provider_registry.register_provider()`.

### Testing
```bash
# Run all tests
pytest tests/ -xvs

# Run specific test
pytest tests/test_react_agent.py::test_simple_query -xvs

# Lint
ruff check src/
```

## Gotchas

1. **Pydantic v2 + LangChain v0.2.x**: LangChain uses `pydantic.v1.BaseModel` for `BaseMessage`. Don't use Pydantic models in `AgentState` — use `TypedDict`.

2. **NIM `bind_tools()`**: The `langchain-nvidia-ai-endpoints` library doesn't support native tool binding. Always use text-based ReAct parsing.

3. **NVIDIA API Key**: Must be in `.ultron/.env` and loaded BEFORE provider registration. Use `load_config()` which searches multiple paths.

4. **Watchdog + Asyncio**: Watchdog runs in a separate thread. Use `asyncio.run_coroutine_threadsafe()` not `asyncio.create_task()`.

5. **Windows Git Bash**: Terminal runs in MSYS2/bash. Use POSIX paths (`/c/Users/...`) and shell commands (`ls`, `grep`), not PowerShell cmdlets.

## File Structure
```
Ultron/
├── src/ultron/
│   ├── agents/
│   │   ├── react_agent.py      # Main ReAct loop
│   │   ├── multi_agent.py      # Orchestrator
│   │   └── roles/              # Planner, Coder, Reviewer, Tester, Documenter
│   ├── cli/
│   │   └── main.py             # Click CLI
│   ├── core/
│   │   ├── config.py           # Settings + env loading
│   │   ├── providers.py        # Provider registry
│   │   ├── providers_nim.py    # NIM provider
│   │   └── router.py           # Model routing
│   ├── output/
│   │   └── schemas.py          # Pydantic response schemas
│   ├── retrieval/
│   │   └── indexer.py          # FAISS + LlamaIndex
│   ├── tools/
│   │   ├── registry.py         # SimpleTool + @tool decorator
│   │   ├── shell.py
│   │   ├── filesystem.py
│   │   ├── git.py
│   │   ├── retrieval.py
│   │   └── diff_applier.py
│   └── utils/
│   │   └── validation.py
├── tests/
├── .ultron/.env                # API keys (NVIDIA_API_KEY)
├── pyproject.toml
├── README.md
├── install.ps1                 # Windows installer
└── install.sh                  # Linux/macOS installer
```

## Release Checklist
- [ ] All tests pass (`pytest tests/ -xvs`)
- [ ] Lint passes (`ruff check src/`)
- [ ] `ultron doctor` shows all green
- [ ] Single-agent mode works
- [ ] Multi-agent mode works
- [ ] Version bumped in `pyproject.toml`
- [ ] CHANGELOG.md updated
- [ ] Git tag created

## Debugging Tips

**Enable verbose logging:**
```bash
ultron -v run "..."
```

**Check model routing:**
```python
from ultron.core.router import model_router, RoutingContext, TaskComplexity
from ultron.core.providers import ModelCapability

ctx = RoutingContext(task_complexity=TaskComplexity.COMPLEX, required_capabilities=[ModelCapability.CODE])
print(model_router.route(ctx))
```

**Test LLM directly:**
```bash
python -c "from langchain_nvidia_ai_endpoints import ChatNVIDIA; llm = ChatNVIDIA(); print(llm.invoke('hi').content)"
```

**Check tools:**
```bash
ultron tools
```