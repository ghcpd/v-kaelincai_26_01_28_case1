"""Secure YAML configuration loading utilities."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Any

import yaml


_ALLOWED_SCALAR_TYPES = (str, int, float, bool, type(None))


@dataclass(frozen=True)
class ConfigLoader:
    """Loads YAML configuration files safely.

    The loader only accepts basic YAML data types:
    - mapping (dict)
    - sequences (list/tuple) with allowed scalar values
    - scalar types: str, int, float, bool, None
    """

    def load_config(self, file_path: str | Path) -> dict[str, Any]:
        """Load and validate a YAML configuration file.

        Args:
            file_path: Relative path to the YAML file.

        Returns:
            A dictionary containing the configuration.

        Raises:
            FileNotFoundError: If the file does not exist.
            ValueError: If the YAML content is invalid or unsafe.
        """
        path = Path(file_path)
        if not path.exists():
            raise FileNotFoundError(f"Config file not found: {file_path}")

        try:
            raw = path.read_text(encoding="utf-8")
            data = yaml.safe_load(raw)
        except (OSError, UnicodeError) as exc:
            raise ValueError("Unable to read configuration file.") from exc
        except yaml.YAMLError as exc:
            raise ValueError("Invalid or unsafe YAML content.") from exc

        if data is None:
            return {}
        if not isinstance(data, dict):
            raise ValueError("Top-level YAML content must be a mapping.")

        self._validate_data(data)
        return data

    def _validate_data(self, data: Any) -> None:
        """Recursively validate YAML content to allow only safe types."""
        if isinstance(data, dict):
            for key, value in data.items():
                if not isinstance(key, str):
                    raise ValueError("All mapping keys must be strings.")
                self._validate_data(value)
            return

        if isinstance(data, list):
            for item in data:
                self._validate_data(item)
            return

        if isinstance(data, _ALLOWED_SCALAR_TYPES):
            return

        raise ValueError("Unsupported data type in configuration.")
