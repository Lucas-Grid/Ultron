"""
FAISS-based Codebase Indexer with incremental updates
"""

import asyncio
import hashlib
import pickle
from pathlib import Path
from typing import List, Optional, Dict
from dataclasses import dataclass
from llama_index.core import VectorStoreIndex, SimpleDirectoryReader, Settings
from llama_index.core.node_parser import CodeSplitter
from llama_index.vector_stores.faiss import FaissVectorStore
from llama_index.embeddings.huggingface import HuggingFaceEmbedding
import faiss
from watchdog.observers import Observer
from watchdog.events import FileSystemEventHandler

from ..core.config import settings
from ..utils.path import resolve_path, ensure_within_workspace


@dataclass
class SearchResult:
    file_path: str
    content: str
    start_line: int
    end_line: int
    score: float
    metadata: Dict


class CodebaseIndexer:
    """Manages codebase indexing with FAISS"""
    
    def __init__(self, workspace_root: Optional[str] = None):
        self.workspace_root = Path(workspace_root or settings.workspace_root).resolve()
        self.index_dir = self.workspace_root / ".ultron" / "index"
        self.index_dir.mkdir(parents=True, exist_ok=True)
        
        self._index: Optional[VectorStoreIndex] = None
        self._query_engine = None
        self._file_hashes: Dict[str, str] = {}
        self._observer: Optional[Observer] = None
        self._initialized = False
    
    async def initialize(self) -> None:
        """Initialize the indexer (lightweight — embedding weights downloaded lazily)."""
        if self._initialized:
            return
        
        # Point LlamaIndex at our local HuggingFace embed model so it never
        # falls back to the default OpenAI model (which needs a network/API key).
        # Constructing the object is cheap; weights download on first inference.
        self._get_embed_model()
        
        Settings.chunk_size = settings.chunk_size
        Settings.chunk_overlap = settings.chunk_overlap
        # Disable LLM for retrieval-only use
        Settings.llm = None
        
        # Setup FAISS
        faiss_index_path = self.index_dir / "faiss.index"
        if faiss_index_path.exists():
            self._faiss_index = faiss.read_index(str(faiss_index_path))
        else:
            # Create new index - 384 dimensions for all-MiniLM-L6-v2
            self._faiss_index = faiss.IndexFlatIP(384)
        
        self._vector_store = FaissVectorStore(faiss_index=self._faiss_index)
        
        # Try to load existing index metadata (does not download embeddings)
        await self._load_or_create_index()
        
        # Start file watcher
        self._start_watcher()
        
        self._initialized = True
    
    def _get_embed_model(self):
        """Lazily construct the HuggingFace embedding model (downloads on first use)."""
        if getattr(self, "_embed_model", None) is None:
            self._embed_model = HuggingFaceEmbedding(
                model_name=settings.embedding_model,
                cache_folder=str(self.index_dir / "embeddings"),
            )
            Settings.embed_model = self._embed_model
        return self._embed_model
    
    async def _load_or_create_index(self) -> None:
        """Load existing index or create new one"""
        try:
            from llama_index.core import StorageContext, load_index_from_storage
            storage_context = StorageContext.from_defaults(
                vector_store=self._vector_store,
                persist_dir=str(self.index_dir / "storage"),
            )
            self._index = load_index_from_storage(storage_context)
            self._query_engine = self._index.as_query_engine(similarity_top_k=10)
            await self._load_file_hashes()
        except Exception:
            # No existing index — create an empty one (defer embedding until first query/reindex)
            from llama_index.core import VectorStoreIndex
            self._index = VectorStoreIndex([], vector_store=self._vector_store)
            self._query_engine = self._index.as_query_engine(similarity_top_k=10)
    
    async def _load_file_hashes(self) -> None:
        """Load cached file hashes"""
        hash_file = self.index_dir / "file_hashes.pkl"
        if hash_file.exists():
            with open(hash_file, 'rb') as f:
                self._file_hashes = pickle.load(f)
    
    async def _save_file_hashes(self) -> None:
        """Save file hashes"""
        hash_file = self.index_dir / "file_hashes.pkl"
        with open(hash_file, 'wb') as f:
            pickle.dump(self._file_hashes, f)
        
        # Also save FAISS index
        faiss.write_index(self._faiss_index, str(self.index_dir / "faiss.index"))
    
    def _get_file_hash(self, path: Path) -> str:
        """Compute file hash"""
        return hashlib.md5(path.read_bytes()).hexdigest()
    
    def _should_index_file(self, path: Path) -> bool:
        """Check if file should be indexed"""
        # Skip hidden files
        if any(part.startswith('.') for part in path.parts):
            return False
        
        # Skip binary/large files
        if path.suffix in {'.pyc', '.pyo', '.pyd', '.so', '.dll', '.exe', '.bin',
                           '.png', '.jpg', '.jpeg', '.gif', '.ico', '.svg',
                           '.pdf', '.zip', '.tar', '.gz', '.whl'}:
            return False
        
        try:
            if path.stat().st_size > 1_000_000:  # 1MB limit
                return False
        except OSError:
            return False
        
        return True
    async def index_files(self, file_paths: List[Path]) -> int:
            """Index specific files"""
            from llama_index.core import Document
            from llama_index.core.node_parser import SentenceSplitter
        
            documents = []
            for path in file_paths:
                if not self._should_index_file(path):
                    continue
                try:
                    content = path.read_text(encoding='utf-8')
                    rel_path = path.relative_to(self.workspace_root)
                    doc = Document(
                        text=content,
                        metadata={
                            "file_path": str(rel_path),
                            "file_hash": self._get_file_hash(path),
                        },
                    )
                    documents.append(doc)
                    self._file_hashes[str(rel_path)] = doc.metadata["file_hash"]
                except Exception:
                    pass
        
            if not documents:
                return 0
        
            # Use simple sentence splitter (no tree-sitter needed)
            splitter = SentenceSplitter(
                chunk_size=settings.chunk_size,
                chunk_overlap=settings.chunk_overlap,
            )
        
            nodes = splitter.get_nodes_from_documents(documents)
        
            # Add to index incrementally - convert to Document objects for compatibility
            for node in nodes:
                # TextNode doesn't have get_doc_id in newer versions
                self._index.insert_nodes([node])
        
            # Persist
            self._index.storage_context.persist(persist_dir=str(self.index_dir / "storage"))
            await self._save_file_hashes()
        
            return len(documents)
    
    async def reindex(self, force: bool = False) -> int:
        """Full reindex of workspace"""
        # Ensure embedding model is loaded before indexing
        self._get_embed_model()
        
        # Find all indexable files
        all_files = []
        for path in self.workspace_root.rglob("*"):
            if path.is_file() and self._should_index_file(path):
                all_files.append(path)
        
        if not all_files:
            return 0
        
        # Clear existing
        self._faiss_index = faiss.IndexFlatIP(384)
        self._vector_store = FaissVectorStore(faiss_index=self._faiss_index)
        
        # Create new index
        from llama_index.core import VectorStoreIndex
        self._index = VectorStoreIndex([], vector_store=self._vector_store)
        
        # Index all
        count = await self.index_files(all_files)
        
        # Recreate query engine
        self._query_engine = self._index.as_query_engine(similarity_top_k=10)
        
        return count
    
    async def query(
        self,
        query: str,
        top_k: int = 5,
        file_pattern: Optional[str] = None,
    ) -> List[SearchResult]:
        """Query the index"""
        if not self._query_engine:
            return []
        
        # Ensure embedding model is available for query embedding
        self._get_embed_model()
        
        # Execute query
        response = await asyncio.get_event_loop().run_in_executor(
            None,
            lambda: self._query_engine.query(query),
        )
        
        results = []
        for node in response.source_nodes:
            metadata = node.metadata
            file_path = metadata.get("file_path", "unknown")
            
            # Filter by pattern if provided
            if file_pattern and not Path(file_path).match(file_pattern):
                continue
            
            results.append(SearchResult(
                file_path=file_path,
                content=node.text,
                start_line=metadata.get("start_line", 0),
                end_line=metadata.get("end_line", 0),
                score=node.score or 0.0,
                metadata=metadata,
            ))
            
            if len(results) >= top_k:
                break
        
        return results
    
    def is_ready(self) -> bool:
        return self._index is not None and self._query_engine is not None
    
    def _start_watcher(self) -> None:
        """Start file system watcher for incremental updates"""
        class IndexEventHandler(FileSystemEventHandler):
            def __init__(self, indexer):
                self.indexer = indexer
                self._loop = None
            
            def _get_loop(self):
                """Get the event loop, creating one if needed (watchdog runs in a thread)."""
                if self._loop is None or self._loop.is_closed():
                    try:
                        self._loop = asyncio.get_event_loop()
                    except RuntimeError:
                        self._loop = asyncio.new_event_loop()
                return self._loop
            
            def on_modified(self, event):
                if not event.is_directory:
                    loop = self._get_loop()
                    asyncio.run_coroutine_threadsafe(
                        self.indexer._handle_file_change(event.src_path), loop
                    )
            
            def on_created(self, event):
                if not event.is_directory:
                    loop = self._get_loop()
                    asyncio.run_coroutine_threadsafe(
                        self.indexer._handle_file_change(event.src_path), loop
                    )
            
            def on_deleted(self, event):
                if not event.is_directory:
                    loop = self._get_loop()
                    asyncio.run_coroutine_threadsafe(
                        self.indexer._handle_file_delete(event.src_path), loop
                    )
        
        self._observer = Observer()
        self._observer.schedule(
            IndexEventHandler(self),
            str(self.workspace_root),
            recursive=True,
        )
        self._observer.start()
    
    async def _handle_file_change(self, path: str) -> None:
        """Handle file modification"""
        try:
            path_obj = Path(path).resolve()
            rel_path = path_obj.relative_to(self.workspace_root)
            
            if not self._should_index_file(path_obj):
                return
            
            new_hash = self._get_file_hash(path_obj)
            old_hash = self._file_hashes.get(str(rel_path))
            
            if new_hash != old_hash:
                await self.index_files([path_obj])
        except Exception:
            pass
    
    async def _handle_file_delete(self, path: str) -> None:
        """Handle file deletion"""
        try:
            path_obj = Path(path).resolve()
            rel_path = path_obj.relative_to(self.workspace_root)
            self._file_hashes.pop(str(rel_path), None)
            await self._save_file_hashes()
        except Exception:
            pass
    
    async def shutdown(self) -> None:
        """Cleanup"""
        if self._observer:
            self._observer.stop()
            self._observer.join()


# Global indexer instance
_indexer: Optional[CodebaseIndexer] = None


def get_indexer(workspace_root: Optional[str] = None) -> CodebaseIndexer:
    """Get or create global indexer"""
    global _indexer
    if _indexer is None:
        _indexer = CodebaseIndexer(workspace_root)
    return _indexer