"""
Secure configuration loader module for parsing YAML config files.

This module provides functionality to load and parse configuration files
in YAML format for the application, using safe deserialization practices.
"""

from __future__ import annotations

import os
import yaml
from typing import Any, Mapping, Sequence


class ConfigLoader:
    """Handles loading and parsing of YAML configuration files securely."""

    #: Allowed scalar types for parsed YAML data
    _ALLOWED_SCALAR_TYPES = (str, int, float, bool, type(None))

    def __init__(self) -> None:
        self.config: dict[str, Any] = {}

    def load_config(self, config_path: str) -> dict[str, Any]:
        """
        Load configuration from a YAML file using a safe loader.

        Args:
            config_path: Relative or absolute path to the YAML configuration file.

        Returns:
            Parsed configuration dictionary.

        Raises:
            FileNotFoundError: If the config file doesn't exist.
            yaml.YAMLError: If YAML parsing fails.
            ValueError: If the parsed YAML contains disallowed types or
                        the top-level structure is not a mapping.
        """
        if not os.path.exists(config_path):
            raise FileNotFoundError(f"Config file not found: {config_path}")

        if not os.path.isfile(config_path):
            raise FileNotFoundError(f"Config path is not a file: {config_path}")

        with open(config_path, "r", encoding="utf-8") as f:
            # Use safe_load to prevent arbitrary code execution/object construction
            data = yaml.safe_load(f)

        # Normalize empty files to empty dict
        if data is None:
            data = {}

        # Enforce that the top-level config is a mapping (dict-like)
        if not isinstance(data, Mapping):
            raise ValueError("Config root must be a mapping (YAML object/dictionary)")

        # Recursively validate that all parsed objects are plain data structures
        self._ensure_plain_data(data)

        self.config = dict(data)  # ensure a concrete dict
        return self.config

    def get_value(self, key: str, default: Any = None) -> Any:
        """
        Get a configuration value by key.

        Args:
            key: Configuration key.
            default: Default value if key not found.

        Returns:
            Configuration value or default.
        """
        return self.config.get(key, default)

    def validate_config(self) -> bool:
        """
        Validate that required configuration keys are present.

        Returns:
            True if config is valid, False otherwise.
        """
        required_keys = ["app_name", "version"]
        return all(key in self.config for key in required_keys)

    def _ensure_plain_data(self, obj: Any, path: str = "$") -> None:
        """
        Recursively validate that the object graph only contains plain data types.

        Allowed types:
            - Scalars: str, int, float, bool, None
            - Sequences: list, tuple
            - Mappings: dict

        Raises:
            ValueError: If any unsupported type is encountered.
        """
        # Scalars
        if isinstance(obj, self._ALLOWED_SCALAR_TYPES):
            return

        # Mapping (dict-like)
        if isinstance(obj, Mapping):
            for k, v in obj.items():
                # Keys should also be plain scalars (typically strings)
                if not isinstance(k, self._ALLOWED_SCALAR_TYPES):
                    raise ValueError(f"Unsupported key type at {path}: {type(k)!r}")
                self._ensure_plain_data(v, path=f"{path}.{k}")
            return

        # Sequence (list/tuple)
        if isinstance(obj, Sequence) and not isinstance(obj, (str, bytes, bytearray)):
            for idx, item in enumerate(obj):
                self._ensure_plain_data(item, path=f"{path}[{idx}]")
            return

        # Anything else is disallowed (e.g., functions, classes, custom objects)
        raise ValueError(f"Unsupported type at {path}: {type(obj)!r}")
