"""
Configuration management for Auto Test Generator.
"""

from functools import lru_cache
from typing import Optional

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
    )

    # GitHub Configuration
    github_token: str = Field(..., description="GitHub Personal Access Token")
    github_repo_owner: str = Field(default="angel-one", description="GitHub repository owner")
    github_repo_name: str = Field(default="amx-core", description="GitHub repository name")

    # Pragya LLM Configuration
    pragya_llm_base_url: str = Field(
        default="http://10.5.80.177:4000/v1",
        description="Pragya LLM API base URL",
    )
    pragya_llm_api_key: str = Field(..., description="Pragya LLM API key")
    pragya_llm_model: str = Field(
        default="openai-gpt-oss-120b-1-0",
        description="Default Pragya LLM model name (fallback)",
    )
    pragya_llm_coding_model: Optional[str] = Field(
        default=None,
        description="Model for coding tasks (test generation, error fixing). Falls back to pragya_llm_model if not set.",
    )
    pragya_llm_analysis_model: Optional[str] = Field(
        default=None,
        description="Model for analysis tasks (planning, review, PR analysis). Falls back to pragya_llm_model if not set.",
    )

    # Slack Configuration
    slack_signing_secret: Optional[str] = Field(
        default=None, description="Slack signing secret for webhook verification"
    )
    slack_bot_token: Optional[str] = Field(default=None, description="Slack bot OAuth token")

    # RAG Configuration
    chroma_persist_directory: str = Field(
        default="./chroma_db",
        description="ChromaDB persistence directory",
    )
    embedding_model: str = Field(
        default="all-MiniLM-L6-v2",
        description="Sentence transformer model for embeddings",
    )

    # Repository Configuration
    repo_path: str = Field(
        default="/Users/Yash.Goyal/amx-core",
        description="Local path to Go repository (used when use_local_repo=True)",
    )
    use_local_repo: bool = Field(
        default=True,
        description="Use local repository path. If False, clone from GitHub on each request.",
    )
    clone_base_dir: str = Field(
        default="./repos",
        description="Base directory for cloned repositories (when use_local_repo=False)",
    )

    # Server Configuration
    server_host: str = Field(default="0.0.0.0", description="Server host")
    server_port: int = Field(default=8080, description="Server port")

    # Agent Configuration
    max_error_retries: int = Field(
        default=3,
        description="Maximum retries for fixing test errors",
    )
    test_execution_timeout: int = Field(
        default=120,
        description="Timeout in seconds for test execution",
    )
    test_pass_threshold: int = Field(
        default=75,
        description="Minimum pass percentage for check to succeed (0-100)",
    )
    
    # Debug/Testing Configuration
    skip_pr_creation: bool = Field(
        default=False,
        description="Skip PR creation (for testing/debugging)",
    )
    skip_git_push: bool = Field(
        default=False,
        description="Skip git push (for testing/debugging)",
    )

    # Logging
    log_level: str = Field(default="INFO", description="Logging level")
    log_format: str = Field(default="json", description="Log format (json or text)")

    @property
    def github_api_url(self) -> str:
        """Get GitHub API URL."""
        return "https://api.github.com"

    @property
    def github_repo_full_name(self) -> str:
        """Get full repository name (owner/repo)."""
        return f"{self.github_repo_owner}/{self.github_repo_name}"


@lru_cache
def get_settings() -> Settings:
    """Get cached settings instance."""
    return Settings()

