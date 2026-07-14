# Ultron

**Hybrid CLI AI Agent** — Autonomous coding assistant powered by NVIDIA NIM models with multi-agent orchestration.

## Features

- 🔧 **9 Built-in Tools** — Shell, filesystem, git, codebase retrieval, diff application
- 🤖 **Multi-Agent Orchestration** — Planner → Coder → Reviewer → Tester → Documenter pipeline
- 🧠 **Text-based ReAct** — Works with NVIDIA NIM models that don't support native function calling
- 🎯 **Model Routing** — Automatically selects the best model for each task type
- 🔄 **Retry Logic** — Handles 503/429 rate limits with exponential backoff
- 📦 **FAISS + LlamaIndex** — Semantic codebase search and retrieval

## Quick Install

### Windows (PowerShell)
```powershell
irm https://raw.githubusercontent.com/Lucas-Grid/Ultron/main/install.ps1 | iex
```

### Linux/macOS
```bash
curl -fsSL https://raw.githubusercontent.com/Lucas-Grid/Ultron/main/install.sh | bash
```

### Manual Install
```bash
git clone https://github.com/Lucas-Grid/Ultron.git
cd Ultron
pip install -e ".[dev]"
ultron doctor
```

## Configuration

Edit `.ultron/.env` with your API keys:

```env
NVIDIA_API_KEY=nvapi-...
# Optional fallbacks:
# ANTHROPIC_API_KEY=...
# OPENAI_API_KEY=...
```

## Usage

### Single-Agent Mode (Direct ReAct)
```bash
# Simple Q&A
python -m ultron --single-agent run "What is 2+2?"

# Tool use
python -m ultron --single-agent run "List all Python files in src/"

# Code creation
python -m ultron --single-agent run "Create a hello() function in test.py"
```

### Multi-Agent Mode (Default)
```bash
# Complex tasks with planning, coding, review, testing
python -m ultron run "Add input validation to the user handler"
```

### Other Commands
```bash
python -m ultron doctor          # Health check
python -m ultron index           # Index codebase for retrieval
python -m ultron providers       # List available models
python -m ultron tools           # List available tools
python -m ultron --help          # Full CLI help
```

## Architecture

### ReAct Agent Loop
```
route_model → retrieve_context → reason → execute_tool → format_output
     ↓                                                    ↓
   (repeat up to max_iterations)                    (final answer)
```

### Multi-Agent Pipeline
```
Planner → Coder → Reviewer → Tester → Documenter → Finalize
   ↓        ↓         ↓          ↓          ↓
  Plan   Implement  Review    Test      Document
```

### Model Routing
Each role agent routes to the best model for its task:
- **Planner**: Reasoning-heavy models (Nemotron 3 Ultra, Claude)
- **Coder**: Code-capable models with tool use support
- **Reviewer**: Analysis-focused models
- **Tester**: Fast models for execution
- **Documenter**: Fast models for writing

## Available Tools

| Tool | Description | Safety |
|------|-------------|--------|
| `shell` | Execute shell commands | Allowlist only |
| `read_file` | Read file content | Safe |
| `write_file` | Create/overwrite files | Requires confirmation |
| `edit_file` | Edit file by string replacement | Requires confirmation |
| `list_dir` | List directory contents | Safe |
| `git` | Git operations | Allowlist only |
| `codebase_retriever` | Semantic code search | Safe |
| `apply_diff` | Apply unified diff | Requires confirmation |
| `check_diff` | Validate diff without applying | Safe |

## Development

### Run Tests
```bash
pytest tests/ -xvs
```

### Lint
```bash
ruff check src/
```

### Add New Tools
```python
from ultron.tools.registry import tool

@tool(
    name="my_tool",
    description="Does something useful",
    category="custom",
)
async def my_tool(arg1: str, arg2: int = 10) -> str:
    """Implementation here"""
    return "result"
```

## Stack

- **Python**: 3.11–3.12
- **LLM**: NVIDIA NIM (primary), Anthropic/OpenAI/Groq (fallback)
- **LangChain**: 0.2.x
- **LangGraph**: 0.2.x
- **FAISS**: Vector store for RAG
- **LlamaIndex**: Embeddings + retrieval
- **Click**: CLI framework

## License

MIT

## Contributing

1. Fork the repo
2. Create a feature branch
3. Run `pytest` before submitting PR
4. Open a PR with description of changes

---

**Built with ❤️ by Lucas Grid** | [GitHub](https://github.com/user/Ultron)