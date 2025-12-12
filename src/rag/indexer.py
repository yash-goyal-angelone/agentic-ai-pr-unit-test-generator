"""
Code indexer for building the RAG database.
"""

import hashlib
from pathlib import Path
from typing import Any, Iterator, Optional

import chromadb
import structlog
from chromadb.config import Settings as ChromaSettings

from ..config import get_settings
from .embeddings import EmbeddingModel, chunk_code, get_embedding_model, prepare_code_for_embedding
from .go_parser import GoFile, GoParser

logger = structlog.get_logger()


class CodeIndexer:
    """
    Indexes Go code into ChromaDB for RAG retrieval.
    """

    def __init__(
        self,
        persist_directory: Optional[str] = None,
        collection_name: str = "go_code",
    ):
        """
        Initialize code indexer.
        
        Args:
            persist_directory: Directory for ChromaDB persistence
            collection_name: Name of the collection
        """
        settings = get_settings()
        self.persist_directory = persist_directory or settings.chroma_persist_directory
        self.collection_name = collection_name
        
        # Initialize ChromaDB
        self._client = chromadb.PersistentClient(
            path=self.persist_directory,
            settings=ChromaSettings(
                anonymized_telemetry=False,
            ),
        )
        
        # Get or create collection
        self._collection = self._client.get_or_create_collection(
            name=self.collection_name,
            metadata={"hnsw:space": "cosine"},
        )
        
        # Initialize parser and embedding model
        self._parser = GoParser()
        self._embedding_model = get_embedding_model()

    @property
    def collection(self):
        """Get ChromaDB collection."""
        return self._collection

    def index_repository(
        self,
        repo_path: str,
        force_reindex: bool = False,
    ) -> int:
        """
        Index an entire Go repository.
        
        Args:
            repo_path: Path to repository root
            force_reindex: Whether to reindex existing files
            
        Returns:
            Number of documents indexed
        """
        repo_path = Path(repo_path)
        if not repo_path.exists():
            raise ValueError(f"Repository path does not exist: {repo_path}")

        logger.info("indexing_repository", path=str(repo_path))
        
        indexed_count = 0
        
        for go_file in self._find_go_files(repo_path):
            try:
                count = self.index_file(go_file, force_reindex)
                indexed_count += count
            except Exception as e:
                logger.warning(
                    "failed_to_index_file",
                    file=str(go_file),
                    error=str(e),
                )
        
        logger.info(
            "indexing_complete",
            documents=indexed_count,
            path=str(repo_path),
        )
        
        return indexed_count

    def _find_go_files(self, repo_path: Path) -> Iterator[Path]:
        """Find all Go files in repository, excluding vendor."""
        for go_file in repo_path.rglob("*.go"):
            # Skip vendor directory
            if "vendor" in go_file.parts:
                continue
            yield go_file

    def index_file(
        self,
        file_path: Path,
        force_reindex: bool = False,
    ) -> int:
        """
        Index a single Go file.
        
        Args:
            file_path: Path to Go file
            force_reindex: Whether to reindex if already exists
            
        Returns:
            Number of documents indexed
        """
        # Generate file ID
        file_id = self._get_file_id(file_path)
        
        # Check if already indexed
        if not force_reindex:
            existing = self._collection.get(
                where={"file_id": file_id},
                limit=1,
            )
            if existing["ids"]:
                logger.debug("file_already_indexed", file=str(file_path))
                return 0
        else:
            # Delete existing entries
            self._collection.delete(where={"file_id": file_id})
        
        # Parse the file
        parsed = self._parser.parse_file(file_path)
        if not parsed:
            return 0
        
        # Read file content
        content = file_path.read_text(encoding="utf-8")
        
        # Determine code type
        code_type = self._determine_code_type(file_path, parsed)
        
        # Create documents from the file
        documents = self._create_documents(file_path, content, parsed, code_type)
        
        if not documents:
            return 0
        
        # Generate embeddings
        texts = [d["text"] for d in documents]
        embeddings = self._embedding_model.embed_batch(texts)
        
        # Prepare for ChromaDB
        ids = [d["id"] for d in documents]
        metadatas = [d["metadata"] for d in documents]
        
        # Add to collection
        self._collection.add(
            ids=ids,
            embeddings=embeddings,
            documents=texts,
            metadatas=metadatas,
        )
        
        logger.debug(
            "indexed_file",
            file=str(file_path),
            documents=len(documents),
        )
        
        return len(documents)

    def _get_file_id(self, file_path: Path) -> str:
        """Generate unique ID for a file."""
        return hashlib.md5(str(file_path).encode()).hexdigest()[:12]

    def _determine_code_type(self, file_path: Path, parsed: GoFile) -> str:
        """Determine the type of code (code, test, mock)."""
        filename = file_path.name.lower()
        
        if "_test.go" in filename:
            return "test"
        elif "mock" in filename:
            return "mock"
        elif "mocks" in str(file_path).lower():
            return "mock"
        else:
            return "code"

    def _create_documents(
        self,
        file_path: Path,
        content: str,
        parsed: GoFile,
        code_type: str,
    ) -> list[dict[str, Any]]:
        """Create indexable documents from a Go file."""
        documents = []
        file_id = self._get_file_id(file_path)
        relative_path = str(file_path)
        
        # Index individual functions
        for func in parsed.functions:
            func_content = self._extract_function_source(content, func)
            if not func_content:
                continue
            
            doc_id = f"{file_id}_{func.name}"
            
            text = prepare_code_for_embedding(
                file_path=relative_path,
                content=func_content,
                code_type=code_type,
            )
            
            documents.append({
                "id": doc_id,
                "text": text,
                "metadata": {
                    "file_id": file_id,
                    "file_path": relative_path,
                    "code_type": code_type,
                    "element_type": "function",
                    "element_name": func.name,
                    "package": parsed.package_name,
                    "is_exported": func.is_exported,
                    "is_test": func.is_test,
                },
            })
        
        # Index structs
        for struct in parsed.structs:
            struct_content = self._extract_struct_source(content, struct)
            if not struct_content:
                continue
            
            doc_id = f"{file_id}_{struct.name}"
            
            text = prepare_code_for_embedding(
                file_path=relative_path,
                content=struct_content,
                code_type=code_type,
            )
            
            documents.append({
                "id": doc_id,
                "text": text,
                "metadata": {
                    "file_id": file_id,
                    "file_path": relative_path,
                    "code_type": code_type,
                    "element_type": "struct",
                    "element_name": struct.name,
                    "package": parsed.package_name,
                    "is_exported": struct.is_exported,
                },
            })
        
        # If file is small or has few elements, also index the whole file
        if len(documents) < 3 or len(content) < 2000:
            chunks = chunk_code(content, max_chunk_size=1500)
            for i, chunk in enumerate(chunks):
                doc_id = f"{file_id}_chunk_{i}"
                
                text = prepare_code_for_embedding(
                    file_path=relative_path,
                    content=chunk,
                    code_type=code_type,
                )
                
                documents.append({
                    "id": doc_id,
                    "text": text,
                    "metadata": {
                        "file_id": file_id,
                        "file_path": relative_path,
                        "code_type": code_type,
                        "element_type": "file_chunk",
                        "chunk_index": i,
                        "package": parsed.package_name,
                    },
                })
        
        return documents

    def _extract_function_source(self, content: str, func) -> str:
        """Extract function source code from file content."""
        lines = content.split("\n")
        if func.start_line > 0 and func.end_line <= len(lines):
            return "\n".join(lines[func.start_line - 1:func.end_line])
        return ""

    def _extract_struct_source(self, content: str, struct) -> str:
        """Extract struct source code from file content."""
        lines = content.split("\n")
        if struct.start_line > 0 and struct.end_line <= len(lines):
            return "\n".join(lines[struct.start_line - 1:struct.end_line])
        return ""

    def get_stats(self) -> dict[str, Any]:
        """Get indexer statistics."""
        count = self._collection.count()
        return {
            "total_documents": count,
            "collection_name": self.collection_name,
            "persist_directory": self.persist_directory,
        }

    def clear(self):
        """Clear all indexed documents."""
        self._client.delete_collection(self.collection_name)
        self._collection = self._client.create_collection(
            name=self.collection_name,
            metadata={"hnsw:space": "cosine"},
        )
        logger.info("cleared_collection", name=self.collection_name)

