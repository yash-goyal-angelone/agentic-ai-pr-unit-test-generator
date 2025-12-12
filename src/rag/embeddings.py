"""
Embedding generation for code chunks.
"""

from functools import lru_cache
from typing import List, Optional

import structlog

from ..config import get_settings

logger = structlog.get_logger()


class EmbeddingModel:
    """
    Wrapper for sentence-transformers embedding model.
    """

    def __init__(self, model_name: Optional[str] = None):
        """
        Initialize embedding model.
        
        Args:
            model_name: Model name. If not provided, reads from settings.
        """
        settings = get_settings()
        self.model_name = model_name or settings.embedding_model
        self._model = None

    @property
    def model(self):
        """Lazy load the model."""
        if self._model is None:
            try:
                from sentence_transformers import SentenceTransformer
                logger.info("loading_embedding_model", model=self.model_name)
                self._model = SentenceTransformer(self.model_name)
            except ImportError:
                logger.error("sentence_transformers_not_installed")
                raise ImportError(
                    "sentence-transformers is required for embeddings. "
                    "Install with: pip install sentence-transformers"
                )
        return self._model

    def embed(self, text: str) -> List[float]:
        """
        Generate embedding for a single text.
        
        Args:
            text: Text to embed
            
        Returns:
            Embedding vector as list of floats
        """
        embedding = self.model.encode(text, convert_to_tensor=False)
        return embedding.tolist()

    def embed_batch(self, texts: List[str], batch_size: int = 32) -> List[List[float]]:
        """
        Generate embeddings for multiple texts.
        
        Args:
            texts: List of texts to embed
            batch_size: Batch size for processing
            
        Returns:
            List of embedding vectors
        """
        logger.debug("embedding_batch", count=len(texts))
        embeddings = self.model.encode(
            texts,
            batch_size=batch_size,
            show_progress_bar=False,
            convert_to_tensor=False,
        )
        return [emb.tolist() for emb in embeddings]

    @property
    def dimension(self) -> int:
        """Get embedding dimension."""
        return self.model.get_sentence_embedding_dimension()


@lru_cache(maxsize=1)
def get_embedding_model() -> EmbeddingModel:
    """Get cached embedding model instance."""
    return EmbeddingModel()


def prepare_code_for_embedding(
    file_path: str,
    content: str,
    code_type: str = "code",
) -> str:
    """
    Prepare code content for embedding.
    
    Adds context like file path and type for better retrieval.
    
    Args:
        file_path: Path to the file
        content: Code content
        code_type: Type of code (code, test, mock)
        
    Returns:
        Prepared text for embedding
    """
    # Add context
    context_parts = [
        f"File: {file_path}",
        f"Type: {code_type}",
        "",
        content,
    ]
    
    return "\n".join(context_parts)


def chunk_code(
    content: str,
    max_chunk_size: int = 1000,
    overlap: int = 100,
) -> List[str]:
    """
    Split code into overlapping chunks.
    
    Args:
        content: Code content to chunk
        max_chunk_size: Maximum chunk size in characters
        overlap: Overlap between chunks
        
    Returns:
        List of code chunks
    """
    if len(content) <= max_chunk_size:
        return [content]

    chunks = []
    lines = content.split("\n")
    current_chunk = []
    current_size = 0

    for line in lines:
        line_size = len(line) + 1  # +1 for newline
        
        if current_size + line_size > max_chunk_size and current_chunk:
            # Save current chunk
            chunks.append("\n".join(current_chunk))
            
            # Start new chunk with overlap
            overlap_lines = []
            overlap_size = 0
            for prev_line in reversed(current_chunk):
                if overlap_size + len(prev_line) > overlap:
                    break
                overlap_lines.insert(0, prev_line)
                overlap_size += len(prev_line) + 1
            
            current_chunk = overlap_lines
            current_size = overlap_size
        
        current_chunk.append(line)
        current_size += line_size

    if current_chunk:
        chunks.append("\n".join(current_chunk))

    return chunks

