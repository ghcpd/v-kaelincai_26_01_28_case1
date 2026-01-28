"""
Secure configuration loader module for parsing YAML config files safely.

This module avoids arbitrary code execution by using PyYAML's safe loader
and enforcing strict type checks on deserialized content.
"""
from __future__ import annotations

import os
from pathlib import Path
from typing import Any, Iterable

import yaml

__all__ = [
    "ConfigLoader",
    "UnsafeConfigError",
    "InvalidConfigError",
]


class UnsafeConfigError(Exception):
    """Raised when a configuration file contains unsafe YAML constructs."""


class InvalidConfigError(Exception):
    """Raised when the configuration structure or types are invalid."""


ALLOWED_SCALAR_TYPES = (str, int, float, bool, type(None))
ALLOWED_TYPES = (dict, list) + ALLOWED_SCALAR_TYPES


def _ensure_allowed_types(obj: Any, path: str = "$") -> None:
    """
    Recursively ensure only allowed JSON-like types exist.
    Raises InvalidConfigError if a disallowed type is found.
    """
    if isinstance(obj, dict):
        for k, v in obj.items():
            if not isinstance(k, str):
                raise InvalidConfigError(f"Invalid key type at {path}: {type(k).__name__}")
            _ensure_allowed_types(v, f"{path}.{k}")
    elif isinstance(obj, list):
        for idx, v in enumerate(obj):
            _ensure_allowed_types(v, f"{path}[{idx}]")
    elif not isinstance(obj, ALLOWED_SCALAR_TYPES):
        raise InvalidConfigError(f"Invalid value type at {path}: {type(obj).__name__}")


class ConfigLoader:
    """Handles loading and parsing of YAML configuration files securely."""

    def __init__(self, required_keys: Iterable[str] | None = None) -> None:
        self.config: dict[str, Any] = {}
        self.required_keys = tuple(required_keys) if required_keys else ("app_name", "version")

    def load_config(self, config_path: str | os.PathLike[str]) -> dict[str, Any]:
        """
        Load configuration from a YAML file securely.

        Args:
            config_path: Path to the YAML configuration file

        Returns:
            Parsed configuration dictionary

        Raises:
            FileNotFoundError: If config file doesn't exist
            UnsafeConfigError: If YAML parsing fails or unsafe constructs are present
            InvalidConfigError: If the config structure/types are invalid
        """
        path = Path(config_path)
        if not path.exists():
            raise FileNotFoundError(f"Config file not found: {config_path}")

        try:
            with path.open("r", encoding="utf-8") as f:
                # Use safe_load to prevent execution of arbitrary objects
                data = yaml.safe_load(f)
        except yaml.YAMLError as e:
            raise UnsafeConfigError(f"Failed to parse YAML safely: {e}") from e

        # Normalize empty files to empty dict
        if data is None:
            data = {}

        if not isinstance(data, dict):
            raise InvalidConfigError("Configuration root must be a mapping (dict)")

        _ensure_allowed_types(data)
        self.config = data
        return self.config

    def get_value(self, key: str, default: Any = None) -> Any:
        """Get a configuration value by key."""
        return self.config.get(key, default)

    def validate_config(self) -> bool:
        """Validate that required configuration keys are present."""
        return all(key in self.config for key in self.required_keys)


def load_config(config_path: str | os.PathLike[str]) -> dict[str, Any]:
    """Convenience function to load config using ConfigLoader."""
    return ConfigLoader().load_config(config_path)
