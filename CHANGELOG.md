# Changelog

All notable changes to Ultron are documented in this file.

## [1.0.0] - 2026-07-14

### Added
- **Core Agent System**
  - ReAct agent with text-based protocol for NVIDIA NIM models
  - Multi-agent orchestrator (Planner → Coder → Reviewer → Tester → Documenter)
  - Model routing based on task complexity and capabilities
  - Retry logic for 503/429 rate limits with exponential backoff
  
- **Tools (9 total)**
  - `shell` — Execute allowlisted shell commands
  - `read_file` / `write_file` / `edit_file` / `list_dir` — Filesystem operations
  - `git` — Safe git operations
  - `codebase_retriever` — Semantic code search with FAISS + LlamaIndex
  - `apply_diff` / `check_diff` — Safe diff application

- **CLI**
  - `ultron run` — Single-shot prompt execution
  - `ultron doctor` — Health checks
  - `ultron index` — Codebase indexing
  - `ultron providers` — List available models
  - `ultron tools` — List available tools
  - `--single-agent` / `--multi-agent` flags

- **Providers**
  - NVIDIA NIM (primary) — `nvidia/nemotron-3-ultra-550b-a55b`, `llama-3.1-70b-instruct`, etc.
  - Anthropic, OpenAI, Groq, Google GenAI, Ollama (fallbacks)

- **Installers**
  - `install.ps1` — Windows PowerShell one-liner
  - `install.sh` — Linux/macOS bash installer

### Technical Details
- LangChain 0.2.x (pinned, avoids 0.3.x conflicts)
- FAISS vector store (replaced ChromaDB due to Windows import issues)
- TypedDict state (avoids Pydantic v1/v2 `BaseMessage` conflicts)
- Custom `SimpleTool` registry (bypasses `StructuredTool.from_function()` Pydantic issues)
- Watchdog file watcher with proper asyncio thread handling

### Known Issues
- NIM models don't support native `bind_tools()` — using text-based ReAct protocol
- Watchdog thread creates new event loop on each file event (minor resource leak)

---

## Version Format
- Major.Minor.Patch following semver
- Date in ISO 8601 format (YYYY-MM-DD)