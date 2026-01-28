"""Test suite for the secure ConfigLoader.

Focus:
- Preserves expected behavior for safe YAML.
- Prevents code execution/object construction via YAML tags.
- Adds defensive tests for common YAML parser abuse patterns.
"""

from __future__ import annotations

import sys
from pathlib import Path

import pytest
import yaml

# Add src to path
sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

from config_loader import ConfigLoader, ConfigSecurityError


class TestConfigLoader:
    def test_load_safe_config(self):
        loader = ConfigLoader()
        config_path = Path(__file__).parent.parent / "data" / "safe_config.yaml"

        config = loader.load_config(str(config_path))

        assert config is not None
        assert config["app_name"] == "MySecureApp"
        assert config["version"] == "1.0.0"
        assert loader.validate_config() is True

    def test_config_file_not_found(self):
        loader = ConfigLoader()
        with pytest.raises(FileNotFoundError):
            loader.load_config("nonexistent_config.yaml")

    def test_malicious_config_code_execution_rejected(self):
        """SECURITY: Malicious YAML must not execute and must not create files."""
        loader = ConfigLoader()
        config_path = Path(__file__).parent.parent / "data" / "malicious_config.yaml"
        marker_file = Path(__file__).parent.parent / "data" / "pwned.txt"

        if marker_file.exists():
            marker_file.unlink()

        with pytest.raises((ConfigSecurityError, yaml.YAMLError)):
            # Either a ConfigSecurityError or a PyYAML parsing error is acceptable,
            # as long as no side effects occur.
            loader.load_config(str(config_path))

        assert not marker_file.exists(), "Malicious YAML caused file creation!"

    def test_malicious_config_env_variable_access_rejected(self):
        """SECURITY: Malicious YAML must not access env and must not dump to file."""
        loader = ConfigLoader()
        config_path = Path(__file__).parent.parent / "data" / "malicious_env_config.yaml"
        env_dump_file = Path(__file__).parent.parent / "data" / "env_dump.txt"

        if env_dump_file.exists():
            env_dump_file.unlink()

        with pytest.raises((ConfigSecurityError, yaml.YAMLError)):
            loader.load_config(str(config_path))

        assert not env_dump_file.exists(), "Malicious YAML caused env dump file creation!"

    def test_reject_non_mapping_top_level(self, tmp_path: Path):
        loader = ConfigLoader()
        p = tmp_path / "list_top_level.yaml"
        p.write_text("- a\n- b\n", encoding="utf-8")

        with pytest.raises(ConfigSecurityError):
            loader.load_config(str(p))

    def test_reject_yaml_aliases(self, tmp_path: Path):
        loader = ConfigLoader()
        p = tmp_path / "aliases.yaml"
        p.write_text(
            "a: &A {k: v}\n"
            "b: *A\n",
            encoding="utf-8",
        )

        with pytest.raises(ConfigSecurityError):
            loader.load_config(str(p))

    def test_reject_oversized_config(self, tmp_path: Path):
        loader = ConfigLoader()
        p = tmp_path / "big.yaml"
        p.write_text("a: " + ("x" * 50) + "\n", encoding="utf-8")

        with pytest.raises(ConfigSecurityError):
            loader.load_config(str(p), max_bytes=10)
