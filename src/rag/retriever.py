"""
Code retriever for RAG queries.
"""

from typing import Any, Optional

import chromadb
import structlog
from chromadb.config import Settings as ChromaSettings

from ..config import get_settings
from .embeddings import get_embedding_model

logger = structlog.get_logger()


class CodeRetriever:
    """
    Retrieves relevant code context from the indexed repository.
    """

    def __init__(
        self,
        persist_directory: Optional[str] = None,
        collection_name: str = "go_code",
    ):
        """
        Initialize code retriever.
        
        Args:
            persist_directory: Directory for ChromaDB persistence
            collection_name: Name of the collection
        """
        settings = get_settings()
        self.persist_directory = persist_directory or settings.chroma_persist_directory
        self.collection_name = collection_name
        
        # Initialize ChromaDB
        try:
            self._client = chromadb.PersistentClient(
                path=self.persist_directory,
                settings=ChromaSettings(
                    anonymized_telemetry=False,
                ),
            )
            
            # Get collection (should exist)
            self._collection = self._client.get_or_create_collection(
                name=self.collection_name,
                metadata={"hnsw:space": "cosine"},
            )
        except Exception as e:
            logger.warning("chromadb_init_error", error=str(e))
            self._collection = None
        
        # Initialize embedding model
        self._embedding_model = get_embedding_model()

    def query(
        self,
        query: str,
        filter_type: Optional[str] = None,
        top_k: int = 5,
        min_relevance: float = 0.3,
    ) -> list[dict[str, Any]]:
        """
        Query for relevant code.
        
        Args:
            query: Query text
            filter_type: Filter by code type (code, test, mock)
            top_k: Number of results to return
            min_relevance: Minimum relevance score (0-1)
            
        Returns:
            List of relevant code documents
        """
        if not self._collection:
            logger.warning("collection_not_initialized")
            return []

        try:
            # Generate query embedding
            query_embedding = self._embedding_model.embed(query)
            
            # Build where clause
            where = None
            if filter_type:
                where = {"code_type": filter_type}
            
            # Query collection
            results = self._collection.query(
                query_embeddings=[query_embedding],
                n_results=top_k,
                where=where,
                include=["documents", "metadatas", "distances"],
            )
            
            # Process results
            documents = []
            for i, doc_id in enumerate(results["ids"][0]):
                distance = results["distances"][0][i] if results["distances"] else 1.0
                relevance = 1 - distance  # Convert distance to similarity
                
                if relevance < min_relevance:
                    continue
                
                document = results["documents"][0][i] if results["documents"] else ""
                metadata = results["metadatas"][0][i] if results["metadatas"] else {}
                
                documents.append({
                    "id": doc_id,
                    "content": document,
                    "file_path": metadata.get("file_path", ""),
                    "code_type": metadata.get("code_type", ""),
                    "element_type": metadata.get("element_type", ""),
                    "element_name": metadata.get("element_name", ""),
                    "package": metadata.get("package", ""),
                    "relevance": relevance,
                })
            
            logger.debug(
                "query_results",
                query=query[:50],
                results=len(documents),
            )
            
            return documents
            
        except Exception as e:
            logger.error("query_error", error=str(e))
            return []

    def get_file_context(
        self,
        file_path: str,
        top_k: int = 10,
    ) -> list[dict[str, Any]]:
        """
        Get all indexed content for a specific file.
        
        Args:
            file_path: Path to file
            top_k: Maximum number of results
            
        Returns:
            List of indexed documents for the file
        """
        if not self._collection:
            return []

        try:
            results = self._collection.get(
                where={"file_path": file_path},
                limit=top_k,
                include=["documents", "metadatas"],
            )
            
            documents = []
            for i, doc_id in enumerate(results["ids"]):
                document = results["documents"][i] if results["documents"] else ""
                metadata = results["metadatas"][i] if results["metadatas"] else {}
                
                documents.append({
                    "id": doc_id,
                    "content": document,
                    "file_path": metadata.get("file_path", ""),
                    "code_type": metadata.get("code_type", ""),
                    "element_type": metadata.get("element_type", ""),
                    "element_name": metadata.get("element_name", ""),
                    "package": metadata.get("package", ""),
                })
            
            return documents
            
        except Exception as e:
            logger.error("get_file_context_error", error=str(e))
            return []

    def get_tests_for_file(
        self,
        source_file_path: str,
    ) -> list[dict[str, Any]]:
        """
        Get existing tests for a source file.
        
        Args:
            source_file_path: Path to source file
            
        Returns:
            List of test documents
        """
        # Convert source path to test path
        test_file_path = source_file_path.replace(".go", "_test.go")
        return self.get_file_context(test_file_path)

    def get_mocks_for_package(
        self,
        package_path: str,
        top_k: int = 5,
    ) -> list[dict[str, Any]]:
        """
        Get mock implementations for a package.
        
        Args:
            package_path: Package path
            top_k: Maximum results
            
        Returns:
            List of mock documents
        """
        return self.query(
            query=f"mock implementation in {package_path}",
            filter_type="mock",
            top_k=top_k,
        )

    def get_similar_tests(
        self,
        function_name: str,
        package_name: str,
        top_k: int = 3,
    ) -> list[dict[str, Any]]:
        """
        Get similar test implementations.
        
        Args:
            function_name: Function name
            package_name: Package name
            top_k: Maximum results
            
        Returns:
            List of similar test documents
        """
        query = f"test for function {function_name} in package {package_name}"
        return self.query(
            query=query,
            filter_type="test",
            top_k=top_k,
        )

    def is_indexed(self) -> bool:
        """Check if the collection has indexed documents."""
        if not self._collection:
            return False
        return self._collection.count() > 0

    def get_stats(self) -> dict[str, Any]:
        """Get retriever statistics."""
        if not self._collection:
            return {"indexed": False, "count": 0}
        
        return {
            "indexed": True,
            "count": self._collection.count(),
            "collection_name": self.collection_name,
        }

