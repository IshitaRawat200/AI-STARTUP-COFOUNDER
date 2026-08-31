"""
Retry configuration settings for LangGraph workflow.

This file defines the maximum retry attempts and backoff strategies
for each node in the workflow. Customize these settings based on
your resilience requirements.
"""

from dataclasses import dataclass


@dataclass
class RetrySettings:
    """Global retry configuration for the workflow."""
    
    # Enable/disable retry mechanism globally
    enable_retries: bool = True
    
    # Maximum refinement loop iterations (separate from node retries)
    max_refinement_iterations: int = 2
    
    # Node-specific retry configurations
    # Format: node_name -> (max_retries, initial_delay_seconds, backoff_multiplier)
    node_configurations: dict = None
    
    def __post_init__(self):
        """Initialize default node configurations if not provided."""
        if self.node_configurations is None:
            self.node_configurations = {
                # Parallel execution nodes (higher retries for analysis agents)
                "technical_agent": {
                    "max_retries": 3,
                    "initial_delay": 1.0,
                    "backoff_multiplier": 2.0,
                    "max_delay": 30.0,
                },
                "marketing_agent": {
                    "max_retries": 3,
                    "initial_delay": 1.0,
                    "backoff_multiplier": 2.0,
                    "max_delay": 30.0,
                },
                "risk_assessment": {
                    "max_retries": 2,
                    "initial_delay": 0.5,
                    "backoff_multiplier": 1.5,
                    "max_delay": 15.0,
                },
                # Convergence node (moderate retries)
                "chief_of_staff": {
                    "max_retries": 2,
                    "initial_delay": 1.0,
                    "backoff_multiplier": 2.0,
                    "max_delay": 20.0,
                },
                # Sink node (minimal retries)
                "final_report": {
                    "max_retries": 1,
                    "initial_delay": 0.5,
                    "backoff_multiplier": 1.0,
                    "max_delay": 5.0,
                },
            }
    
    def get_node_config(self, node_name: str) -> dict:
        """Get retry configuration for a specific node."""
        return self.node_configurations.get(
            node_name,
            {
                "max_retries": 2,
                "initial_delay": 1.0,
                "backoff_multiplier": 2.0,
                "max_delay": 20.0,
            }
        )
    
    def set_node_config(self, node_name: str, config: dict) -> None:
        """Update retry configuration for a specific node."""
        self.node_configurations[node_name] = config
    
    def to_dict(self) -> dict:
        """Convert settings to dictionary."""
        return {
            "enable_retries": self.enable_retries,
            "max_refinement_iterations": self.max_refinement_iterations,
            "node_configurations": self.node_configurations,
        }


# Global instance - can be customized per deployment
retry_settings = RetrySettings()


def get_retry_settings() -> RetrySettings:
    """Get the global retry settings instance."""
    return retry_settings


def configure_retry_settings(**kwargs) -> None:
    """
    Configure global retry settings.
    
    Usage:
        configure_retry_settings(
            enable_retries=True,
            max_refinement_iterations=3,
        )
    """
    global retry_settings
    for key, value in kwargs.items():
        if hasattr(retry_settings, key):
            setattr(retry_settings, key, value)


def print_retry_config() -> None:
    """Print current retry configuration for debugging."""
    settings = get_retry_settings()
    print("\n" + "=" * 70)
    print("RETRY CONFIGURATION")
    print("=" * 70)
    print(f"Retries enabled: {settings.enable_retries}")
    print(f"Max refinement iterations: {settings.max_refinement_iterations}")
    print("\nNode-specific configurations:")
    for node_name, config in settings.node_configurations.items():
        print(f"\n  {node_name}:")
        for key, value in config.items():
            print(f"    {key}: {value}")
    print("\n" + "=" * 70 + "\n")
