"""
Long-term Memory — Vector-based persistent memory across sessions
"""

import json
from typing import Dict, Any, Optional
from pathlib import Path
from dataclasses import dataclass, asdict
from datetime import datetime

from ..core.config import settings
from ..utils.path import get_workspace_root


@dataclass
class MemoryEntry:
    session_id: str
    timestamp: str
    user_query: str
    agent_response: Dict[str, Any]
    metadata: Dict[str, Any]


class LongTermMemory:
    """Persistent memory stored as JSON files per session"""
    
    def __init__(self, workspace_root: Optional[str] = None):
        self.workspace_root = Path(workspace_root or get_workspace_root()).resolve()
        self.memory_dir = self.workspace_root / ".ultron" / "memory"
        self.memory_dir.mkdir(parents=True, exist_ok=True)
    
    async def save_session(self, session_id: str, state: Any) -> None:
        """Save session state to disk"""
        entry = MemoryEntry(
            session_id=session_id,
            timestamp=datetime.utcnow().isoformat(),
            user_query=getattr(state, 'user_query', ''),
            agent_response=self._extract_response(state),
            metadata=getattr(state, 'metadata', {}),
        )
        
        file_path = self.memory_dir / f"{session_id}.json"
        file_path.write_text(json.dumps(asdict(entry), indent=2))
    
    def _extract_response(self, state: Any) -> Dict[str, Any]:
        """Extract structured response from state"""
        if hasattr(state, 'structured_output') and state.structured_output:
            return state.structured_output.model_dump() if hasattr(state.structured_output, 'model_dump') else str(state.structured_output)
        return {}
    
    async def load_session(self, session_id: str) -> Optional[MemoryEntry]:
        """Load session from disk"""
        file_path = self.memory_dir / f"{session_id}.json"
        if not file_path.exists():
            return None
        data = json.loads(file_path.read_text())
        return MemoryEntry(**data)
    
    async def list_sessions(self) -> list[str]:
        """List all saved sessions"""
        return [f.stem for f in self.memory_dir.glob("*.json")]
    
    async def search_sessions(self, query: str) -> list[MemoryEntry]:
        """Simple text search across sessions"""
        results = []
        for file_path in self.memory_dir.glob("*.json"):
            try:
                entry = MemoryEntry(**json.loads(file_path.read_text()))
                if query.lower() in entry.user_query.lower():
                    results.append(entry)
            except Exception:
                pass
        return results