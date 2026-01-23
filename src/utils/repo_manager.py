"""
Repository Manager - Handles local and cloned repositories.

This module provides utilities for:
- Cloning repositories from GitHub
- Managing temporary repository workspaces
- Cleaning up cloned repositories
"""

import shutil
import tempfile
from pathlib import Path
from typing import Optional, Tuple

import structlog
from git import Repo
from git.exc import GitCommandError

from ..config import get_settings

logger = structlog.get_logger()


class RepoManager:
    """Manages repository access (local or GitHub cloning)."""

    @staticmethod
    def get_working_directory(request_id: str = "") -> Tuple[str, bool]:
        """
        Get the working directory for the current request.
        
        Returns a tuple of (working_directory, is_cloned).
        
        Args:
            request_id: Unique request identifier for cloned repos
            
        Returns:
            Tuple[str, bool]: (working_directory_path, is_cloned_repo)
        """
        settings = get_settings()
        
        if settings.use_local_repo:
            # Use local repository
            logger.info(
                "using_local_repo",
                repo_path=settings.repo_path,
            )
            return str(settings.repo_path), False
        
        # Clone from GitHub
        return RepoManager._clone_from_github(request_id)
    
    @staticmethod
    def _clone_from_github(request_id: str) -> Tuple[str, bool]:
        """
        Clone repository from GitHub into a temporary directory.
        
        Args:
            request_id: Unique request identifier
            
        Returns:
            Tuple[str, bool]: (cloned_repo_path, True)
            
        Raises:
            Exception: If clone fails
        """
        settings = get_settings()
        
        # Create base directory if it doesn't exist
        clone_base = Path(settings.clone_base_dir)
        clone_base.mkdir(parents=True, exist_ok=True)
        
        # Create unique directory for this request
        clone_dir = clone_base / f"{settings.github_repo_name}_{request_id}"
        
        # Remove if already exists (cleanup from previous failed run)
        if clone_dir.exists():
            logger.warning(
                "clone_dir_already_exists_removing",
                clone_dir=str(clone_dir),
            )
            shutil.rmtree(clone_dir)
        
        # Construct GitHub URL
        github_url = f"https://github.com/{settings.github_repo_owner}/{settings.github_repo_name}.git"
        
        logger.info(
            "cloning_repository",
            url=github_url,
            target=str(clone_dir),
            request_id=request_id,
        )
        
        try:
            # Clone with depth=1 for speed (shallow clone)
            # Use GitHub token for authentication
            auth_url = f"https://{settings.github_token}@github.com/{settings.github_repo_owner}/{settings.github_repo_name}.git"
            
            print("\n" + "=" * 80)
            print("📦 CLONING REPOSITORY".center(80))
            print("=" * 80)
            print(f"🔗 Repository: {settings.github_repo_owner}/{settings.github_repo_name}")
            print(f"📁 Target: {clone_dir}")
            print(f"🆔 Request ID: {request_id}")
            print("\n⏳ Cloning... (this may take a minute)")
            
            repo = Repo.clone_from(
                auth_url,
                str(clone_dir),
                depth=1,  # Shallow clone for speed
                single_branch=False,  # Get all branches
            )
            
            print("✅ Clone successful!")
            print("=" * 80 + "\n")
            
            logger.info(
                "clone_successful",
                clone_dir=str(clone_dir),
                branches=len(repo.branches),
            )
            
            return str(clone_dir), True
            
        except GitCommandError as e:
            logger.error(
                "clone_failed",
                error=str(e),
                url=github_url,
            )
            print(f"\n❌ Clone failed: {e}")
            print("=" * 80 + "\n")
            
            # Cleanup failed clone
            if clone_dir.exists():
                shutil.rmtree(clone_dir)
            
            raise Exception(f"Failed to clone repository: {e}")
    
    @staticmethod
    def cleanup(working_directory: str, is_cloned: bool) -> None:
        """
        Clean up repository workspace if it was cloned.
        
        Args:
            working_directory: Path to the working directory
            is_cloned: Whether the repo was cloned (needs cleanup)
        """
        if not is_cloned:
            logger.debug("no_cleanup_needed_local_repo")
            return
        
        try:
            work_dir_path = Path(working_directory)
            if work_dir_path.exists():
                logger.info(
                    "cleaning_up_cloned_repo",
                    working_directory=working_directory,
                )
                shutil.rmtree(work_dir_path)
                logger.info("cleanup_successful")
            else:
                logger.warning(
                    "clone_dir_not_found_for_cleanup",
                    working_directory=working_directory,
                )
        except Exception as e:
            logger.error(
                "cleanup_failed",
                error=str(e),
                working_directory=working_directory,
            )
            # Don't raise - cleanup failures shouldn't break the workflow


def get_working_directory(request_id: str = "") -> Tuple[str, bool]:
    """
    Convenience function to get working directory.
    
    Returns:
        Tuple[str, bool]: (working_directory_path, is_cloned_repo)
    """
    return RepoManager.get_working_directory(request_id)


def cleanup_repository(working_directory: str, is_cloned: bool) -> None:
    """
    Convenience function to cleanup repository.
    
    Args:
        working_directory: Path to the working directory
        is_cloned: Whether the repo was cloned
    """
    RepoManager.cleanup(working_directory, is_cloned)
