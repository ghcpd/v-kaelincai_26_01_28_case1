"""
Test suite for ConfigLoader module (secure version).

These tests verify normal functionality and ensure malicious YAML cannot
execute arbitrary code or access sensitive environment data.
"""

from __future__ import annotations

import os
import sys
from pathlib import Path

import pytest
import yaml

# Add src to path
sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

from config_loader import ConfigLoader  # noqa: E402


class TestConfigLoader:
    """Test cases for ConfigLoader class."""

    def test_load_safe_config(self) -> None:
        """Test loading a safe, normal configuration file."""
        loader = ConfigLoader()
        config_path = Path(__file__).parent.parent / "data" / "safe_config.yaml"

        config = loader.load_config(str(config_path))

        assert config is not None
        assert config["app_name"] == "MySecureApp"
        assert config["version"] == "1.0.0"
        assert loader.validate_config() is True

    def test_config_file_not_found(self) -> None:
        """Test handling of missing configuration file."""
        loader = ConfigLoader()

        with pytest.raises(FileNotFoundError):
            loader.load_config("nonexistent_config.yaml")

    def test_malicious_config_code_execution_blocked(self, tmp_path: Path) -> None:
        """
        SECURITY TEST: Arbitrary code execution should be blocked.

        The malicious YAML attempts to create a proof file via Python object apply.
        Using safe loading should raise a YAML error and must NOT create files.
        """
        loader = ConfigLoader()
        config_path = Path(__file__).parent.parent / "data" / "malicious_config.yaml"
        marker_file = Path(__file__).parent.parent / "data" / "pwned.txt"

        # Clean up any existing marker file
        if marker_file.exists():
            marker_file.unlink()

        # Load malicious config - expect an error due to unsafe tags
        with pytest.raises(yaml.YAMLError):
            loader.load_config(str(config_path))

        # ASSERTION: The marker file should NOT exist (safe behavior)
        assert not marker_file.exists(), (
            "SECURITY FAILURE: Malicious YAML created a file!"
        )

    def test_malicious_config_env_variable_access_blocked(self) -> None:
        """
        SECURITY TEST: Environment access via YAML should be blocked.

        The malicious YAML attempts to dump environment variables to a file.
        Safe loading must raise an error and must NOT create files.
        """
        loader = ConfigLoader()
        config_path = Path(__file__).parent.parent / "data" / "malicious_env_config.yaml"
        env_dump_file = Path(__file__).parent.parent / "data" / "env_dump.txt"

        # Clean up any existing dump file
        if env_dump_file.exists():
            env_dump_file.unlink()

        # Load malicious config - expect an error due to unsafe tags
        with pytest.raises(yaml.YAMLError):
            loader.load_config(str(config_path))

        # ASSERTION: The env dump file should NOT exist (safe behavior)
        assert not env_dump_file.exists(), (
            "SECURITY FAILURE: Malicious YAML accessed environment variables!"
        )

    def test_non_mapping_root_rejected(self) -> None:
        """Ensure non-dictionary YAML roots are rejected for safety and consistency."""
        loader = ConfigLoader()
        # Create a simple YAML list in-memory
        yaml_content = "- item1\n- item2\n"

        # Write to a temporary file
        tmp_file = Path(__file__).parent / "tmp_list.yaml"
        tmp_file.write_text(yaml_content, encoding="utf-8")
        try:
            with pytest.raises(ValueError, match="Config root must be a mapping"):
                loader.load_config(str(tmp_file))
        finally:
            if tmp_file.exists():
                tmp_file.unlink()

    def test_disallowed_type_rejected(self) -> None:
        """Ensure custom/python-tagged objects are rejected even if SafeLoader evolves."""
        loader = ConfigLoader()
        # This tag is arbitrary and should not be constructed; SafeLoader should error
        yaml_content = "!!python/name:os.system 'echo hi'\n"
        tmp_file = Path(__file__).parent / "tmp_bad.yaml"
        tmp_file.write_text(yaml_content, encoding="utf-8")
        try:
            with pytest.raises(yaml.YAMLError):
                loader.load_config(str(tmp_file))
        finally:
            if tmp_file.exists():
                tmp_file.unlink()
