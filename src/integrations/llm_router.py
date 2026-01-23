"""
Multi-model LLM router for task-based model selection.

Distributes load across different models based on task type:
- Coding tasks (test generation, error fixing) → Qwen/Coding model
- Analysis tasks (planning, review, PR analysis) → OpenAI/Analysis model
"""

from typing import Literal, Optional
import structlog

from .pragya_llm import PragyaLLM
from ..config import get_settings

logger = structlog.get_logger()

TaskType = Literal["coding", "analysis"]


def get_llm_for_task(task_type: TaskType) -> PragyaLLM:
    """
    Get appropriate LLM client based on task type.
    
    This enables load distribution across multiple models:
    - 'coding' tasks use pragya_llm_coding_model (e.g., Qwen for code generation)
    - 'analysis' tasks use pragya_llm_analysis_model (e.g., OpenAI for planning/review)
    
    Falls back to pragya_llm_model if specific model not configured.
    
    Args:
        task_type: Type of task ('coding' or 'analysis')
        
    Returns:
        Configured PragyaLLM client for the task type
        
    Examples:
        >>> # For test generation
        >>> llm = get_llm_for_task('coding')
        >>> 
        >>> # For test planning
        >>> llm = get_llm_for_task('analysis')
    """
    settings = get_settings()
    
    # Determine which model to use
    if task_type == "coding":
        model = settings.pragya_llm_coding_model or settings.pragya_llm_model
        logger.debug("selected_coding_model", model=model)
    elif task_type == "analysis":
        model = settings.pragya_llm_analysis_model or settings.pragya_llm_model
        logger.debug("selected_analysis_model", model=model)
    else:
        # Fallback to default
        model = settings.pragya_llm_model
        logger.warning("unknown_task_type", task_type=task_type, using_default=True)
    
    # Create and return LLM client with selected model
    return PragyaLLM(model=model)


def get_coding_llm() -> PragyaLLM:
    """
    Convenience function to get LLM for coding tasks.
    
    Returns:
        PragyaLLM configured for code generation
    """
    return get_llm_for_task("coding")


def get_analysis_llm() -> PragyaLLM:
    """
    Convenience function to get LLM for analysis tasks.
    
    Returns:
        PragyaLLM configured for analysis/planning
    """
    return get_llm_for_task("analysis")
