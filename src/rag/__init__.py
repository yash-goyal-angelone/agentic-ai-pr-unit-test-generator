"""
RAG (Retrieval-Augmented Generation) system for Go code context.
"""

from .indexer import CodeIndexer
from .retriever import CodeRetriever

__all__ = ["CodeIndexer", "CodeRetriever"]

