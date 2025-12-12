#!/usr/bin/env python3
"""
Script to index the amx-core repository for RAG retrieval.

This creates embeddings for:
- Existing test files
- Mock patterns
- Related source code

Usage:
    python scripts/index_repo.py
"""

import sys
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from src.rag.indexer import CodeIndexer
from src.config import get_settings


def main():
    settings = get_settings()
    repo_path = Path(settings.repo_path)
    
    if not repo_path.exists():
        print(f"❌ Repository not found: {repo_path}")
        sys.exit(1)
    
    print("=" * 80)
    print("🔍 INDEXING GO REPOSITORY FOR RAG")
    print("=" * 80)
    print(f"\n📁 Repository: {repo_path}")
    print(f"💾 Vector DB: {settings.chroma_persist_directory}")
    print()
    
    # Create indexer
    indexer = CodeIndexer()
    
    print("🔨 Building index...")
    print("   This may take a few minutes for large repositories...")
    print()
    
    # Index the repository
    total_docs = indexer.index_repository(
        repo_path=str(repo_path),
        force_reindex=True  # Force full reindex
    )
    
    # Print statistics
    print("\n" + "=" * 80)
    print("✅ INDEXING COMPLETE")
    print("=" * 80)
    print(f"\n📊 Statistics:")
    print(f"   • Total documents indexed: {total_docs}")
    print()
    print("✨ Repository is now ready for RAG-enhanced test generation!")
    print("=" * 80)


if __name__ == "__main__":
    main()
