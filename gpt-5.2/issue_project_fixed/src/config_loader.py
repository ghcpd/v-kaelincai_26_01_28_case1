"""Configuration loader module for parsing YAML config files.

Security notes:
- Uses a restricted loader based on `yaml.SafeLoader`.
- Rejects YAML aliases/anchors to reduce DoS risk.
- Rejects non-mapping top-level documents.
- Enforces a maximum file size.
"""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Any, Dict, Optional

import yaml


class ConfigSecurityError(ValueError):
    """Raised when a configuration file is rejected for security reasons."""


class _NoAliasSafeLoader(yaml.SafeLoader):
    """SafeLoader variant that rejects aliases/anchors."""

    def compose_node(self, parent, index):  # type: ignore[override]
        # Aliases are resolved during composition; block them early to prevent
        # entity-expansion style DoS ("billion laughs").
        if self.check_event(yaml.AliasEvent):
            raise ConfigSecurityError("YAML aliases/anchors are not allowed")
        return super().compose_node(parent, index)


@dataclass
class ConfigLoader:
    """Handles loading and parsing of YAML configuration files."""

    config: Dict[str, Any] = None  # type: ignore[assignment]

    def __post_init__(self) -> None:
        if self.config is None:
            self.config = {}

    def load_config(self, config_path: str, *, max_bytes: int = 1_048_576) -> Dict[str, Any]:
        """Load configuration from a YAML file.

        Args:
            config_path: Path to the YAML configuration file.
            max_bytes: Maximum number of bytes allowed for the config file.

        Returns:
            Parsed configuration dictionary.

        Raises:
            FileNotFoundError: If config file doesn't exist.
            ConfigSecurityError: If config is rejected for security reasons.
            yaml.YAMLError: If YAML parsing fails.
        """
        path = Path(config_path)
        if not path.exists():
            raise FileNotFoundError(f"Config file not found: {config_path}")

        if path.stat().st_size > max_bytes:
            raise ConfigSecurityError(f"Config file too large (>{max_bytes} bytes)")

        # Read as text to avoid implicit encoding behavior.
        text = path.read_text(encoding="utf-8")

        try:
            loaded = yaml.load(text, Loader=_NoAliasSafeLoader)
        except ConfigSecurityError:
            raise
        except yaml.YAMLError:
            # Preserve PyYAML exception type for callers.
            raise
        except Exception as exc:  # Defensive: unexpected loader behavior
            raise ConfigSecurityError("Failed to safely parse configuration") from exc

        if loaded is None:
            self.config = {}
            return self.config

        if not isinstance(loaded, dict):
            raise ConfigSecurityError("Top-level YAML document must be a mapping")

        self.config = loaded
        return self.config

    def get_value(self, key: str, default: Optional[Any] = None) -> Any:
        """Get a configuration value by key."""
        return self.config.get(key, default)

    def validate_config(self) -> bool:
        """Validate that required configuration keys are present."""
        required_keys = ["app_name", "version"]
        return all(key in self.config for key in required_keys)
