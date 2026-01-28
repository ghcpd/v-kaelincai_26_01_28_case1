"""
Test suite for the secure ConfigLoader module.

These tests verify that safe configurations load correctly and that
malicious YAML inputs cannot execute code or access environment data.
"""
from __future__ import annotations

import os
from pathlib import Path

import pytest
import yaml

# Add src to path for local imports
import sys
sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

from config_loader import ConfigLoader  # noqa: E402


DATA_DIR = Path(__file__).parent.parent / "data"


class TestConfigLoader:
    """Test cases for ConfigLoader class."""

    def test_load_safe_config(self):
        loader = ConfigLoader()
        config_path = DATA_DIR / "safe_config.yaml"

        config = loader.load_config(str(config_path))

        assert config is not None
        assert config["app_name"] == "MySecureApp"
        assert config["version"] == "1.0.0"
        assert loader.validate_config() is True

    def test_config_file_not_found(self):
        loader = ConfigLoader()
        with pytest.raises(FileNotFoundError):
            loader.load_config("nonexistent_config.yaml")

    def test_malicious_config_code_execution_blocked(self):
        """
        SECURITY: Malicious YAML must not execute arbitrary code.

        The malicious file attempts to create `data/pwned.txt` via
        `!!python/object/apply:builtins.open`. Safe loader should raise
        a YAML error and must not create the file.
        """
        loader = ConfigLoader()
        config_path = DATA_DIR / "malicious_config.yaml"
        marker_file = DATA_DIR / "pwned.txt"

        if marker_file.exists():
            marker_file.unlink()

        with pytest.raises(yaml.YAMLError):
            loader.load_config(str(config_path))

        assert not marker_file.exists(), "Malicious YAML should not create files"

    def test_malicious_config_env_variable_access_blocked(self, monkeypatch):
        """
        SECURITY: Malicious YAML must not access environment variables.

        The malicious file attempts to dump environment variables to
        `data/env_dump.txt` via unsafe tags. Safe loader should raise
        and must not create the file.
        """
        # Set a sentinel env var to ensure it cannot be leaked
        monkeypatch.setenv("SECRET_TOKEN", "super-secret")

        loader = ConfigLoader()
        config_path = DATA_DIR / "malicious_env_config.yaml"
        dump_file = DATA_DIR / "env_dump.txt"

        if dump_file.exists():
            dump_file.unlink()

        with pytest.raises(yaml.YAMLError):
            loader.load_config(str(config_path))

        assert not dump_file.exists(), "Malicious YAML should not dump environment"

    def test_non_mapping_root_raises_value_error(self, tmp_path: Path):
        loader = ConfigLoader()
        yaml_file = tmp_path / "list_root.yaml"
        yaml_file.write_text("- 1\n- 2\n", encoding="utf-8")

        with pytest.raises(ValueError):
            loader.load_config(str(yaml_file))

    def test_empty_file_returns_empty_dict(self, tmp_path: Path):
        loader = ConfigLoader()
        yaml_file = tmp_path / "empty.yaml"
        yaml_file.write_text("", encoding="utf-8")

        cfg = loader.load_config(str(yaml_file))
        assert cfg == {}
        assert loader.validate_config() is False
