"""
Retry mechanism for LangGraph workflow nodes.

This module provides robust retry handling for node execution:
- Per-node retry tracking
- Configurable max retries per node via retry_config.py
- Exponential backoff with configurable delays
- Error logging and tracking
- Graceful degradation when retries exhausted
- State persistence for audit trail
"""

import time
import logging
from typing import Callable, Any, Dict
from functools import wraps

logger = logging.getLogger(__name__)


def retry_node(node_name: str):
    """
    Decorator to add retry logic to node functions.
    
    Retrieves retry configuration from retry_config module and applies
    exponential backoff between attempts. Tracks retry history in state.
    
    Args:
        node_name: Name of the node for config lookup and logging
    
    Returns:
        Decorated function with retry logic
    """
    def decorator(func: Callable) -> Callable:
        @wraps(func)
        def wrapper(state: Dict[str, Any]):
            """Wrap node execution with retry logic."""
            
            # Import here to avoid circular imports
            from .retry_config import get_retry_settings
            
            settings = get_retry_settings()
            
            # Skip retries if disabled
            if not settings.enable_retries:
                logger.info(f"[{node_name}] Retries disabled, executing once")
                return func(state)
            
            # Get node-specific configuration
            config = settings.get_node_config(node_name)
            max_retries = config.get("max_retries", 2)
            initial_delay = config.get("initial_delay", 1.0)
            backoff_multiplier = config.get("backoff_multiplier", 2.0)
            max_delay = config.get("max_delay", 60.0)
            
            # Initialize retry tracking in state if needed
            if "node_retries" not in state:
                state["node_retries"] = {}
            if "node_errors" not in state:
                state["node_errors"] = {}
            
            last_error = None
            
            for attempt in range(max_retries + 1):
                try:
                    logger.info(
                        f"[{node_name}] Executing (attempt {attempt + 1}/{max_retries + 1})"
                    )
                    
                    result = func(state)
                    
                    # Success - reset retry counter
                    state["node_retries"][node_name] = 0
                    logger.info(f"[{node_name}] ✓ Execution succeeded on attempt {attempt + 1}")
                    
                    return result
                
                except Exception as e:
                    last_error = e
                    current_attempt = attempt + 1
                    
                    error_msg = f"[{node_name}] Error on attempt {current_attempt}/{max_retries + 1}: {str(e)}"
                    logger.error(error_msg)
                    
                    # Store error in state for audit trail
                    state["node_errors"][node_name] = {
                        "attempt": current_attempt,
                        "error": str(e),
                        "timestamp": time.time(),
                        "max_retries": max_retries,
                    }
                    
                    # If we have retries left, wait and retry
                    if attempt < max_retries:
                        delay = initial_delay * (backoff_multiplier ** attempt)
                        delay = min(delay, max_delay)  # Cap at max_delay
                        
                        retries_remaining = max_retries - attempt
                        logger.warning(
                            f"[{node_name}] Retrying in {delay:.2f}s "
                            f"({retries_remaining} retries remaining)"
                        )
                        time.sleep(delay)
                    else:
                        logger.error(
                            f"[{node_name}] Max retries ({max_retries}) exhausted. "
                            f"Last error: {str(e)}"
                        )
            
            # All retries exhausted
            state["node_retries"][node_name] = max_retries + 1
            
            # Re-raise with context
            raise RuntimeError(
                f"[{node_name}] Failed after {max_retries + 1} attempts. "
                f"Last error: {str(last_error)}"
            ) from last_error
        
        return wrapper
    
    return decorator


def get_retry_summary(state: Dict[str, Any]) -> Dict[str, Any]:
    """
    Extract retry and error information from state.
    
    Useful for debugging and monitoring workflow execution.
    
    Args:
        state: Workflow state containing retry tracking
    
    Returns:
        Dictionary with retry summary including attempts and errors per node
    """
    return {
        "node_retries": state.get("node_retries", {}),
        "node_errors": state.get("node_errors", {}),
        "total_retries": sum(state.get("node_retries", {}).values()),
        "failed_nodes": [
            node_name 
            for node_name, count in state.get("node_retries", {}).items() 
            if count > 0
        ],
    }


def log_retry_summary(state: Dict[str, Any]) -> None:
    """
    Log retry summary to logger.
    
    Args:
        state: Workflow state with retry tracking
    """
    summary = get_retry_summary(state)
    
    if summary["total_retries"] > 0:
        logger.info("\n" + "=" * 60)
        logger.info("RETRY SUMMARY")
        logger.info("=" * 60)
        logger.info(f"Total retries across workflow: {summary['total_retries']}")
        logger.info(f"Nodes with retries: {summary['failed_nodes']}")
        
        for node_name, retry_count in summary["node_retries"].items():
            if retry_count > 0:
                error_info = state.get("node_errors", {}).get(node_name, {})
                logger.info(f"\n{node_name}:")
                logger.info(f"  Retry count: {retry_count}")
                logger.info(f"  Last error: {error_info.get('error', 'N/A')}")
        
        logger.info("\n" + "=" * 60)
