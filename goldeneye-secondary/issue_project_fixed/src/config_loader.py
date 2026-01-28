"""
Secure configuration loader module for parsing YAML config files.

Key security measures:
- Uses `yaml.safe_load` to prevent arbitrary object construction
- Validates that the top-level YAML node is a mapping (dict)
- Provides clear error handling while keeping functionality for safe configs
"""
from __future__ import annotations

import os
from pathlib import Path
from typing import Any, Mapping

import yaml


class ConfigLoader:
    """Handles loading and parsing of YAML configuration files securely."""

    def __init__(self) -> None:
        self.config: dict[str, Any] = {}

    def load_config(self, config_path: str | os.PathLike[str]) -> dict[str, Any]:
        """
        Load configuration from a YAML file using a safe loader.

        Args:
            config_path: Path to the YAML configuration file.

        Returns:
            Parsed configuration dictionary.

        Raises:
            FileNotFoundError: If config file does not exist or is not a file.
            ValueError: If the YAML does not produce a mapping at the root.
            yaml.YAMLError: If YAML parsing fails (e.g., unsafe tags encountered).
        """
        path = Path(config_path)

        if not path.exists() or not path.is_file():
            raise FileNotFoundError(f"Config file not found: {config_path}")

        with path.open("r", encoding="utf-8") as fh:
            # SECURITY: safe_load prevents execution of arbitrary Python objects / tags
            data = yaml.safe_load(fh)

        # Normalize empty files to an empty dict
        if data is None:
            data = {}

        if not isinstance(data, Mapping):
            raise ValueError("Top-level YAML content must be a mapping (dictionary)")

        # Store as a plain dict for internal use
        self.config = dict(data)
        return self.config

    def get_value(self, key: str, default: Any = None) -> Any:
        """Get a configuration value by key."""
        return self.config.get(key, default)

    def validate_config(self) -> bool:
        """
        Validate that required configuration keys are present.

        Returns:
            True if required keys exist, False otherwise.
        """
        required_keys = ["app_name", "version"]
        return all(key in self.config for key in required_keys)
