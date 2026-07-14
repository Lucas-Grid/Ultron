# Graph Report - .  (2026-07-14)

## Corpus Check
- cluster-only mode — file stats not available

## Summary
- 2006 nodes · 4056 edges · 347 communities (69 shown, 278 thin omitted)
- Extraction: 92% EXTRACTED · 8% INFERRED · 0% AMBIGUOUS · INFERRED: 320 edges (avg confidence: 0.55)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `b5447f23`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- main.js
- ModelSpec
- ReActAgent
- g
- o
- V
- c
- r
- w
- schemas.py
- main.py
- onload
- a
- ShortTermMemory
- cost_tracker.py
- main.js
- renderContextHeader
- constructor
- u
- resolve_path
- CodebaseIndexer
- p
- fire
- SimpleTool
- add
- y
- onOpen
- MultiAgentOrchestrator
- .get
- _handleMouseDown
- __init__.py
- startRuns
- error
- .push
- runTurn
- .getWidth
- installKeyHandler
- e
- S
- onOpen
- d
- tracer.py
- t
- Le
- .register
- b
- config.py
- ._bindKeys
- OllamaProvider
- _
- registerInteraction
- ._verifyIntegers
- i
- onload
- handleWheel
- buildSearchOverlay
- Re
- ModelRouter
- manifest.json
- spawn
- _reflowSmaller
- manifest.json
- serialize
- validate_tool_call
- F
- createTab
- .splice
- ._route_model_node
- .estimate_tokens
- .estimate_tokens
- install.sh script
- app.json
- __init__.py
- ...
- Adding a New Provider
- Adding a New Tool
- Architecture
- Common Tasks
- Core Components
- Debugging Tips
- File Structure
- Gotchas
- Key Patterns
- Lint
- LLM outputs:
- Release Checklist
- Run all tests
- Run specific test
- src/ultron/core/providers_custom.py
- src/ultron/tools/my_tool.py
- Stack
- Testing
- Ultron Development Guidelines
- [1.0.0] - 2026-07-14
- Added
- Changelog
- Known Issues
- Technical Details
- Version Format
- 10.1 Schemas (src/ultron/output/schemas.py)
- 10.2 Parser (src/ultron/output/parser.py)
- 10. OUTPUT SCHEMAS — STRUCTURED OUTPUT
- 11.1 Tracer (src/ultron/observability/tracer.py)
- 11.2 Token Counter (src/ultron/observability/token_counter.py)
- 11.3 Cost Tracker (src/ultron/observability/cost_tracker.py)
- 11. OBSERVABILITY & COST TRACKING
- 12.1 PyInstaller Spec (packaging/pyinstaller.spec)
- 12.2 Windows Installer (packaging/ultron.iss)
- 12.3 Build Script (scripts/build_executable.py)
- 12. PACKAGING & DISTRIBUTION
- 13.1 Unix Installer (scripts/install.sh)
- 13.2 Windows Installer (scripts/install.ps1)
- 13. INSTALLATION SCRIPTS
- 14.1 Verification Checklist
- 14.2 Unit Tests (tests/unit/test_providers.py)
- 14.3 Integration Tests (tests/integration/test_react_agent.py)
- 14. VERIFICATION & TESTING
- 15.1 Pre-Release Checklist
- 15.2 Release Process
- 15. DEPLOYMENT CHECKLIST
- 16.1 Adding a New Tool
- 16.2 Adding a New Provider
- 16.3 Adding a New Agent Role
- 16. EXTENDING ULTRON
- 17. TROUBLESHOOTING
- 18. SUMMARY
- 1. Determine required capabilities
- 1. HIGH-LEVEL ARCHITECTURE
- 1. Update version in pyproject.toml
- 2. If provider forced, use only that provider
- 2. Tag release
- 2. TECHNOLOGY STACK — LOCKED VERSIONS
- 3. Build artifacts
- 3. Filter by prefer_local
- 3. PROJECT STRUCTURE
- 4.1 Provider Interface (src/ultron/core/providers.py)
- 4.2 NVIDIA NIM Provider Implementation (src/ultron/core/providers_nim.py)
- 4.3 Additional Providers (Anthropic, OpenAI, Ollama, Groq, Google)
- 4.4 Model Router — Intelligent Selection (src/ultron/core/router.py)
- 4. Create Windows installer
- 4. Find best model
- 4. PROVIDER ABSTRACTION LAYER — CRITICAL COMPONENT
- 5.1 ReAct Agent with Structured Output (src/ultron/agents/react_agent.py)
- 5.2 Multi-Agent Graph (src/ultron/agents/multi_agent.py)
- 5. CORE AGENT IMPLEMENTATION
- 5. Upload to GitHub Releases
- 6.1 Tool Registry (src/ultron/tools/registry.py)
- 6.2 Core Tools Implementation
- 6. TOOL SYSTEM — COMPLETE IMPLEMENTATION
- 6. Update install scripts with new version
- 7.1 Indexer (src/ultron/retrieval/indexer.py)
- 7. RETRIEVAL SYSTEM — LLAMAINDEX INTEGRATION
- 8.1 Main CLI (src/ultron/cli/main.py)
- 8.2 Package Entry Point (src/ultron/__main__.py)
- 8. CLI ENTRY POINT — `ultron` COMMAND
- 9.1 Settings (src/ultron/core/config.py)
- 9.2 Example .env ( .env.example)
- 9. CONFIGURATION SYSTEM
- === FALLBACK PROVIDERS (Optional) ===
- === OBSERVABILITY (LangSmith) ===
- === PRIMARY PROVIDER: NVIDIA NIM ===
- Add to index incrementally
- Add to PATH (user scope)
- Add to PATH if needed
- Add tool result to conversation
- Agent behavior
- Agent nodes
- Agent Role Implementations
- Allowlisted commands for safety
- Apply the diff
- Auto-register on import
- Auto-registered via decorator
- Autonomous Build Specification for a Hybrid Claude Code + Hermes Agent CLI
- Bind tools for function calling
- Build: pyinstaller packaging/pyinstaller.spec
- Build prompt with system prompt + conversation
- Capability match bonus
- Check capability match
- Check context window
- Check cost budget
- Check for structured output (final response)
- Check indexer
- Check provider health (skip for local)
- Check providers
- Check workspace
- Clean previous builds
- Clear existing
- CLI & UX
- Complexity → minimum capability requirements
- Conditional: reason → execute_tool OR format_output
- Conditional routing
- Configure LlamaIndex settings
- Context window bonus
- Core Orchestration
- Cost control
- Cost efficiency (lower cost = higher score for simple tasks)
- Create agent
- Create fresh index
- Create install dir
- Create install directory
- Create StructuredTool which auto-generates args_schema
- Decorator for easy registration
- Detect architecture
- Detect platform
- Display response
- Download
- Download URL
- Download URL (GitHub Releases)
- Edges
- Embedding
- Emergency fallback — any available model
- Ensure proper closing
- Entry point for `python -m ultron`
- Estimated based on model pricing
- Execute query
- Fallback to cl100k_base (GPT-4/Claude compatible)
- Filter by pattern if provided
- Find all indexable files
- First, validate
- Fix trailing commas
- Fix unescaped newlines in strings
- Generate unified diff
- Get key from https://build.nvidia.com/
- Get model
- Global counter
- Global indexer instance
- Global registry
- Global registry instance
- Global router instance
- Global settings instance
- Global tracer
- Global tracker
- Implementation
- In production, cache health check results
- Index all
- Initialize config
- Initialize indexer
- Initialize tracing
- Inject as system context
- Invoke
- Known good models for coding — capabilities inferred from model name
- Last resort: assume entire content is JSON
- Load file hashes
- Logging
- Map arch
- Model defaults
- NIM Model Catalog — Update as NIM adds models
- No subcommand — start interactive REPL
- Nodes
- Observability
- Output parser utilities
- packaging/pyinstaller.spec
- Persist
- Prefer local for privacy/offline
- Prefer NIM (primary provider)
- Provider Abstraction — NVIDIA NIM PRIMARY
- Provider API Keys (NIM primary)
- pyproject.toml — EXACT VERSIONS FOR REPRODUCIBLE BUILDS
- Recreate query engine
- Register
- Register all filesystem tools
- Register the tool
- Retrieval & RAG
- Return custom LangChain model
- Routing functions
- Run in thread pool for async
- Run PyInstaller
- Safety
- Sandbox (Docker)
- Save to long-term memory
- Score model (higher = better)
- scripts/install.ps1 — Windows PowerShell installer
- scripts/install.sh — Unix/Linux/macOS installer
- Security & Safety
- Setup ChromaDB
- Should be: NIM → Anthropic → OpenAI → Groq → Google → Ollama
- Should have tools registered
- Show thinking indicator
- Simple query that should produce answer
- Simplified — in production, use a dedicated planner LLM call
- Skip hidden, binary, large files
- src/ultron/agents/roles/security_reviewer.py
- src/ultron/core/providers_anthropic.py
- src/ultron/core/providers_custom.py
- src/ultron/core/providers_ollama.py — LOCAL MODELS
- src/ultron/tools/my_tool.py
- Start file watcher
- Structured Output & Validation
- Structured output support
- Tool use support
- Tools & Utilities
- Try to find bare JSON object
- Try to find JSON in markdown code fences
- Try to get model-specific encoder
- Try to load existing index
- Try to parse from last message
- Try to repair common issues
- Ultron CLI AI Agent — MASTER_PLAN.md
- Ultron Configuration — Copy to .ultron/.env in your workspace
- Use code-aware splitter
- Use only security-relevant tools
- Use retrieval tool if available
- Validate args
- Web search (optional)
- Workspace
- Write diff to temp file
- ultron
- Add New Tools
- ANTHROPIC_API_KEY=...
- Architecture
- Available Tools
- Code creation
- Complex tasks with planning, coding, review, testing
- Configuration
- Contributing
- Development
- Features
- License
- Lint
- Linux/macOS
- Manual Install
- Model Routing
- Multi-Agent Mode (Default)
- Multi-Agent Pipeline
- OPENAI_API_KEY=...
- Optional fallbacks:
- Other Commands
- Quick Install
- ReAct Agent Loop
- Run Tests
- Simple Q&A
- Single-Agent Mode (Direct ReAct)
- Stack
- Tool use
- Ultron
- Usage
- Windows (PowerShell)

## God Nodes (most connected - your core abstractions)
1. `o` - 129 edges
2. `g()` - 113 edges
3. `constructor()` - 84 edges
4. `r()` - 79 edges
5. `a()` - 57 edges
6. `V` - 56 edges
7. `w()` - 51 edges
8. `c()` - 48 edges
9. `u()` - 46 edges
10. `d()` - 45 edges

## Surprising Connections (you probably didn't know these)
- `constructor()` --indirect_call--> `F()`  [INFERRED]
  Project/.obsidian/plugins/hermes-console/main.js → .obsidian/plugins/hermes-agent/main.js
- `i` --indirect_call--> `F()`  [INFERRED]
  Project/.obsidian/plugins/hermes-console/main.js → .obsidian/plugins/hermes-agent/main.js
- `p()` --indirect_call--> `F()`  [INFERRED]
  Project/.obsidian/plugins/hermes-console/main.js → .obsidian/plugins/hermes-agent/main.js
- `r()` --indirect_call--> `F()`  [INFERRED]
  Project/.obsidian/plugins/hermes-console/main.js → .obsidian/plugins/hermes-agent/main.js
- `_renderRows()` --indirect_call--> `F()`  [INFERRED]
  Project/.obsidian/plugins/hermes-console/main.js → .obsidian/plugins/hermes-agent/main.js

## Import Cycles
- None detected.

## Communities (347 total, 278 thin omitted)

### Community 0 - "main.js"
Cohesion: 0.02
Nodes (45): addDecoration(), addEscHandler(), _addLineToZone(), addListener(), areSelectionValuesReversed(), compositionend(), compositionupdate(), didOptionsChange() (+37 more)

### Community 1 - "ModelSpec"
Cohesion: 0.05
Nodes (41): ABC, AnthropicProvider, BaseChatModel, BaseMessage, Anthropic Provider — Best Code Reasoning Fallback, GroqProvider, BaseChatModel, BaseMessage (+33 more)

### Community 2 - "ReActAgent"
Cohesion: 0.05
Nodes (54): Ultron Agents Package, LangGraph Multi-Agent Coordination — Specialized agents for complex tasks. Plann, Any, Core ReAct Agent — The heart of Ultron. Combines: Reasoning + Acting + Structure, Retrieve relevant codebase context using RAG, Main entry point — runs the full ReAct loop, Stream intermediate steps for real-time UI, Production-ready ReAct agent with:     - Dynamic model routing per task     - St (+46 more)

### Community 5 - "V"
Cohesion: 0.06
Nodes (3): selectAll(), selectLines(), V

### Community 6 - "c"
Cohesion: 0.06
Nodes (22): addLineToLink(), addMarker(), addOscHandler(), buildAutocomplete(), c(), clearAllMarkers(), clearMarkers(), fn() (+14 more)

### Community 7 - "r"
Cohesion: 0.07
Nodes (10): addRefreshCallback(), delete(), forEachByKey(), getKeyIterator(), _innerRefresh(), insert(), r(), refresh() (+2 more)

### Community 8 - "w"
Cohesion: 0.09
Nodes (10): _addCallbacks(), _batchedMemoryCleanup(), _convertViewportColToCharacterIndex(), getJoinedCharacters(), _getJoinedRanges(), _getWordAt(), scroll(), _selectToWordAt() (+2 more)

### Community 9 - "schemas.py"
Cohesion: 0.07
Nodes (29): LLM reasoning step — decides next action.                  Uses text-based ReAct, Ensure final output is properly structured, Error handling and recovery, Decide next step in ReAct loop, Check if message contains structured output, Generate tool descriptions for the system prompt., Parse text-based ReAct output (THOUGHT/ACTION/FINAL ANSWER).                  Re, extract_code_changes() (+21 more)

### Community 10 - "main.py"
Cohesion: 0.10
Nodes (34): Context, cli(), display_response(), doctor(), handle_slash_command(), index(), main(), providers() (+26 more)

### Community 11 - "onload"
Cohesion: 0.09
Nodes (33): activateTerminal(), Ai(), allowNextWorkspaceClose(), authorizeTerminalViewCloses(), bn(), closeTerminal(), createNewTab(), ds() (+25 more)

### Community 12 - "a"
Cohesion: 0.09
Nodes (4): a(), charProperties(), qi(), wcwidth()

### Community 13 - "ShortTermMemory"
Cohesion: 0.09
Nodes (15): AIMessage, LongTermMemory, MemoryEntry, Any, Persistent memory stored as JSON files per session, Save session state to disk, Extract structured response from state, Load session from disk (+7 more)

### Community 14 - "cost_tracker.py"
Cohesion: 0.10
Nodes (16): Encoding, BudgetStatus, CostTracker, get_cost_tracker(), Cost Tracking & Budgeting — Enforces spending limits, Tracks and enforces cost budgets, Estimate cost for a turn, Check if turn fits within budget (+8 more)

### Community 15 - "main.js"
Cohesion: 0.11
Nodes (21): ae(), Ce(), deleteConversation(), fe(), graphCachePath(), He(), hermesHomeCandidates(), historyPath() (+13 more)

### Community 16 - "renderContextHeader"
Cohesion: 0.08
Nodes (29): buildObsidianContextPreviewPayload(), captureObsidianContextForSubmit(), en(), getActiveSession(), getCandidate(), Gr(), Hi(), isActiveNoteContextEnabled() (+21 more)

### Community 17 - "constructor"
Cohesion: 0.11
Nodes (28): addEncoding(), addProtocol(), _clearLiveRegion(), clearRange(), constructor(), _createAccessibilityTreeNode(), enable(), _handleChar() (+20 more)

### Community 19 - "resolve_path"
Cohesion: 0.12
Nodes (22): Long-term Memory — Vector-based persistent memory across sessions, FAISS-based Codebase Indexer with incremental updates, edit_file_tool(), list_dir_tool(), Filesystem Operations — Read, Write, Edit, Diff with safety, List directory contents.      Args:         path: Directory path (default curren, Read file with pagination.      Args:         path: File path to read         of, Write file with directory creation.      Args:         path: File path to write (+14 more)

### Community 20 - "CodebaseIndexer"
Cohesion: 0.13
Nodes (12): CodebaseIndexer, Path, Load cached file hashes, Check if file should be indexed, Full reindex of workspace, Start file system watcher for incremental updates, Handle file modification, Manages codebase indexing with FAISS (+4 more)

### Community 21 - "p"
Cohesion: 0.09
Nodes (27): addCsiHandler(), addDcsHandler(), check(), clearListeners(), dispose(), emitOne(), filter(), findFirst() (+19 more)

### Community 22 - "fire"
Cohesion: 0.08
Nodes (27): Ae(), clearAndLeak(), _createElement(), deleteAndLeak(), _deliver(), _deliverQueue(), _destroyLinesCache(), _doRefreshDecorations() (+19 more)

### Community 23 - "SimpleTool"
Cohesion: 0.10
Nodes (13): Register a tool from a function., Register a tool from a function (auto-generates name/description)., Lightweight tool wrapper that avoids Pydantic v1/v2 schema conflicts., Get all registered tools., Get tools filtered by category., List all tool metadata., Alias for get_all_tools for compatibility., Extract parameter names, types, and defaults from the function signature. (+5 more)

### Community 24 - "add"
Cohesion: 0.14
Nodes (24): add(), captureSession(), closeTab(), compositionstart(), confirmAndKillTab(), _createLinkUnderlineEvent(), destroyAll(), editTab() (+16 more)

### Community 26 - "onOpen"
Cohesion: 0.11
Nodes (23): analyze(), cssSize(), $e(), fitToView(), gatherNotes(), Ie(), onOpen(), openHistory() (+15 more)

### Community 27 - "MultiAgentOrchestrator"
Cohesion: 0.08
Nodes (10): MultiAgentOrchestrator, MultiAgentState, TypedDict, LangGraph state for multi-agent workflow (TypedDict avoids Pydantic conflicts)., Orchestrates specialized agents for complex multi-step tasks.     Each agent has, AgentState, TypedDict, Build the LangGraph ReAct loop (+2 more)

### Community 28 - ".get"
Cohesion: 0.16
Nodes (4): computeLeakingDisposables(), getRootParent(), has(), _removeIntersectingLinks()

### Community 29 - "_handleMouseDown"
Cohesion: 0.10
Nodes (23): _addMouseDownListeners(), _areCoordsInSelection(), clearSelection(), _dragScroll(), _fireEventIfSelectionChanged(), _fireOnSelectionChange(), _getMouseBufferCoords(), getWrappedRangeForLine() (+15 more)

### Community 30 - "__init__.py"
Cohesion: 0.14
Nodes (17): apply_diff_tool(), check_diff_tool(), Safe Diff Application — Validates and applies unified diffs, Apply unified diff safely.      Args:         diff: Unified diff content to appl, Check diff validity.      Args:         diff: Unified diff to validate, Ultron Tools — All tools are registered on import. Importing this module trigger, Tool Registry — Central registry for all tools  Bypasses LangChain's StructuredT, Decorator to register a function as a tool. (+9 more)

### Community 31 - "startRuns"
Cohesion: 0.16
Nodes (22): authHeaders(), base(), be(), ee(), getCapabilities(), getModelInfos(), jsonRequest(), listModels() (+14 more)

### Community 32 - "error"
Cohesion: 0.10
Nodes (17): checkInstalled(), debug(), download(), error(), _evalLazyOptionalParams(), getPlatformInfo(), getStatus(), getStatusMessage() (+9 more)

### Community 33 - ".push"
Cohesion: 0.12
Nodes (13): _addStyle(), _applyMinimumContrast(), createInstance(), createRow(), _getContrastCache(), _mergeRanges(), rn(), translateBufferLineToString() (+5 more)

### Community 34 - "runTurn"
Cohesion: 0.15
Nodes (22): activateTab(), activeTab(), clearGreeting(), closeTab(), createAssistantMessage(), j(), loadResolvedModel(), Me() (+14 more)

### Community 35 - ".getWidth"
Cohesion: 0.23
Nodes (10): _bufferColsToStringOffset(), _findInLine(), findNextWithSelection(), findPreviousWithSelection(), getCell(), getLine(), _isCharWordSeparator(), _isWholeWord() (+2 more)

### Community 36 - "installKeyHandler"
Cohesion: 0.11
Nodes (16): an(), clearResults(), clearSelectedDecoration(), disable(), _handleBufferActivate(), handleTrim(), installKeyHandler(), ln() (+8 more)

### Community 37 - "e"
Cohesion: 0.16
Nodes (17): constructor(), display(), e(), getNames(), getPluginDir(), getUserLoadErrors(), load(), renderAddColorRow() (+9 more)

### Community 38 - "S"
Cohesion: 0.12
Nodes (8): _announceCharacters(), _createSelectionElement(), forEach(), _handleSelectionChange(), handleSelectionChanged(), k(), _renderRows(), S()

### Community 39 - "onOpen"
Cohesion: 0.14
Nodes (17): applyPendingState(), applyTabBarPosition(), at(), bs(), consumeOutputDirty(), fit(), fitActive(), installVerticalTabResize() (+9 more)

### Community 40 - "d"
Cohesion: 0.12
Nodes (12): _cancelCallback(), d(), end(), get(), _measure(), print(), put(), _requestCallback() (+4 more)

### Community 41 - "tracer.py"
Cohesion: 0.17
Nodes (10): get_tracer(), init_tracing(), _null_context, Observability — LangSmith integration with local fallback, Convenience decorator for agent steps, Unified tracing for LangSmith and local, Context manager for tracing an operation, trace_agent_step() (+2 more)

### Community 42 - "t"
Cohesion: 0.21
Nodes (15): activate(), be(), event(), f(), _fireOnCanvasResize(), _handleMouseUp(), n(), provideLinks() (+7 more)

### Community 43 - "Le"
Cohesion: 0.13
Nodes (16): applyHermesHookStatus(), _applyStyles(), clear(), clearHighlightDecorations(), cn(), createActiveDecoration(), createHighlightDecorations(), _createResultDecorations() (+8 more)

### Community 44 - ".register"
Cohesion: 0.17
Nodes (10): _queueRefresh(), _refreshCanvasDimensions(), _refreshColorZonePadding(), _refreshDecorations(), _refreshDrawConstants(), _refreshDrawHeightConstants(), _registerBufferChangeListeners(), _registerDecorationListeners() (+2 more)

### Community 46 - "config.py"
Cohesion: 0.18
Nodes (12): BaseSettings, _find_env_file(), get_settings(), load_config(), Configuration Management — Pydantic Settings with env file support, Get or lazily initialize settings, Lazy proxy that initializes settings on first attribute access, Load config from workspace .env file.          Searches for .env in:     1. <wor (+4 more)

### Community 48 - "OllamaProvider"
Cohesion: 0.15
Nodes (6): OllamaProvider, BaseChatModel, BaseMessage, Local Ollama provider — auto-discovers pulled models, Query Ollama for locally available models, Force refresh model list

### Community 49 - "_"
Cohesion: 0.23
Nodes (12): _(), _askForLink(), _checkLinkProviderResult(), _clearCurrentLink(), entries(), _getMouseEventScrollAmount(), _handleHover(), _handleMouseMove() (+4 more)

### Community 50 - "registerInteraction"
Cohesion: 0.24
Nodes (13): draw(), drawHoverLabels(), hitTest(), localPos(), loop(), openNote(), radius(), registerInteraction() (+5 more)

### Community 53 - "i"
Cohesion: 0.18
Nodes (5): clearTextureAtlas(), _fullRefresh(), i, setRenderer(), triggerBinaryEvent()

### Community 54 - "onload"
Cohesion: 0.29
Nodes (10): activateGraphView(), activateView(), analyzeFromCommand(), getActiveMarkdownView(), loadSettings(), onload(), sendNote(), sendSelection() (+2 more)

### Community 55 - "handleWheel"
Cohesion: 0.29
Nodes (10): _applyScrollModifier(), _bubbleScroll(), _clearSmoothScrollState(), getLinesScrolled(), _getPixelsScrolled(), handleTouchMove(), handleWheel(), scrollLines() (+2 more)

### Community 56 - "buildSearchOverlay"
Cohesion: 0.33
Nodes (10): buildSearchOverlay(), clearDecorations(), findNext(), _findNextAndSelect(), findPrevious(), _findPreviousAndSelect(), _fireResults(), _highlightAllMatches() (+2 more)

### Community 57 - "Re"
Cohesion: 0.20
Nodes (10): Di(), dn(), find(), hn(), Ht(), Mt(), Re(), Ri() (+2 more)

### Community 59 - "ModelRouter"
Cohesion: 0.24
Nodes (5): ModelRouter, Score model based on multiple factors, Estimate cost for a single turn, Intelligent model routing with NIM-first strategy.     Falls back through: NIM →, Select best model for the given context

### Community 60 - "manifest.json"
Cohesion: 0.22
Nodes (8): author, authorUrl, description, id, isDesktopOnly, minAppVersion, name, version

### Community 62 - "spawn"
Cohesion: 0.29
Nodes (8): Br(), Ir(), ki(), Mr(), Or(), Se(), spawn(), Ti()

### Community 63 - "_reflowSmaller"
Cohesion: 0.36
Nodes (7): fillViewportRows(), getBlankLine(), getNullCell(), _reflow(), _reflowLarger(), _reflowLargerAdjustViewport(), _reflowSmaller()

### Community 64 - "manifest.json"
Cohesion: 0.25
Nodes (7): author, description, id, isDesktopOnly, minAppVersion, name, version

### Community 65 - "serialize"
Cohesion: 0.33
Nodes (6): serialize(), serializeAsHTML(), _serializeBufferAsHTML(), _serializeBufferByRange(), _serializeBufferByScrollback(), _serializeModes()

### Community 66 - "validate_tool_call"
Cohesion: 0.29
Nodes (5): Execute tool calls from the last AI message, Any, Validation Utilities — Input validation for tools, Validate tool arguments against the tool's parameter schema.      With SimpleToo, validate_tool_call()

### Community 67 - "F"
Cohesion: 0.33
Nodes (6): B(), F(), getVaultBasePath(), we(), workingFolderPath(), Ye()

### Community 68 - "createTab"
Cohesion: 0.33
Nodes (3): createTab(), es(), ts()

## Knowledge Gaps
- **281 isolated node(s):** `id`, `name`, `version`, `minAppVersion`, `description` (+276 more)
  These have ≤1 connection - possible missing edges or undocumented components.
- **278 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `o` connect `o` to `main.js`, `c`, `r`, `constructor`, `p`, `y`, `.get`, `startRuns`, `e`, `S`, `d`, `t`, `b`, `_`, `.clone`, `i`, `buildSearchOverlay`, `._setCursor`, `._moveCursor`, `_reflowSmaller`, `.print`, `.splice`, `.measure`?**
  _High betweenness centrality (0.071) - this node is a cross-community bridge._
- **Why does `g()` connect `g` to `main.js`, `V`, `c`, `w`, `constructor`, `fire`, `add`, `y`, `onOpen`, `startRuns`, `error`, `.push`, `.getWidth`, `installKeyHandler`, `e`, `S`, `d`, `t`, `.register`, `._bindKeys`, `_`, `._verifyIntegers`, `i`, `serialize`, `createTab`, `.splice`, `.measure`?**
  _High betweenness centrality (0.064) - this node is a cross-community bridge._
- **Why does `V` connect `V` to `main.js`, `.print`, `.measure`, `._bindKeys`, `u`, `._verifyIntegers`, `y`?**
  _High betweenness centrality (0.037) - this node is a cross-community bridge._
- **Are the 14 inferred relationships involving `o` (e.g. with `.onMultipleOptionChange()` and `._setupOptions()`) actually correct?**
  _`o` has 14 INFERRED edges - model-reasoned connections that need verification._
- **Are the 17 inferred relationships involving `g()` (e.g. with `jsonRequest()` and `onOpen()`) actually correct?**
  _`g()` has 17 INFERRED edges - model-reasoned connections that need verification._
- **Are the 18 inferred relationships involving `constructor()` (e.g. with `_()` and `F()`) actually correct?**
  _`constructor()` has 18 INFERRED edges - model-reasoned connections that need verification._
- **Are the 17 inferred relationships involving `r()` (e.g. with `addRefreshCallback()` and `buildAutocomplete()`) actually correct?**
  _`r()` has 17 INFERRED edges - model-reasoned connections that need verification._