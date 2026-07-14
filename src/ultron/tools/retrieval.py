"""
Codebase Retrieval Tool — LlamaIndex-powered semantic search
"""

from typing import Optional

from ..tools.registry import tool, tool_registry
from ..retrieval.indexer import get_indexer


@tool(
    name="codebase_retriever",
    description="Search the indexed codebase for relevant functions, classes, or documentation. Use before editing unfamiliar code.",
    category="retrieval",
)
async def codebase_retriever_tool(
    query: str,
    top_k: int = 5,
    file_pattern: Optional[str] = None,
) -> str:
    """Retrieve relevant code snippets from vector index.

    Args:
        query: Natural language query for code search
        top_k: Number of results to return (default 5)
        file_pattern: Glob pattern to filter files (optional)
    """
    try:
        indexer = get_indexer()
        if not indexer.is_ready():
            return "Error: Codebase not indexed. Run 'ultron index' first."

        results = await indexer.query(
            query=query,
            top_k=top_k,
            file_pattern=file_pattern,
        )

        if not results:
            return "No relevant code found for query."

        output = [f"Found {len(results)} relevant snippets:\n"]
        for i, r in enumerate(results, 1):
            output.append(f"=== Result {i} (score: {r.score:.3f}) ===")
            output.append(f"File: {r.file_path}")
            output.append(f"Lines: {r.start_line}-{r.end_line}")
            output.append(f"Content:\n{r.content}\n")

        return "\n".join(output)
    except Exception as e:
        return f"Error during retrieval: {str(e)}"
