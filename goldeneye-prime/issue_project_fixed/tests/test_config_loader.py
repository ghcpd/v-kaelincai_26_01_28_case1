"""
Test suite for secure ConfigLoader module.
"""
import os
from pathlib import Path
import tempfile
import pytest

# Add src to path
import sys
sys.path.insert(0, str(Path(__file__).parent.parent / 'src'))

from config_loader import ConfigLoader, UnsafeConfigError, InvalidConfigError


DATA_DIR = Path(__file__).parent.parent / 'data'


class TestConfigLoader:
    def test_load_safe_config(self):
        loader = ConfigLoader()
        config_path = DATA_DIR / 'safe_config.yaml'

        config = loader.load_config(str(config_path))

        assert config is not None
        assert config['app_name'] == 'MySecureApp'
        assert config['version'] == '1.0.0'
        assert loader.validate_config() is True

    def test_config_file_not_found(self):
        loader = ConfigLoader()
        with pytest.raises(FileNotFoundError):
            loader.load_config('nonexistent_config.yaml')

    def test_malicious_config_code_execution_blocked(self):
        loader = ConfigLoader()
        config_path = DATA_DIR / 'malicious_config.yaml'
        marker_file = DATA_DIR / 'pwned.txt'
        if marker_file.exists():
            marker_file.unlink()

        with pytest.raises(UnsafeConfigError):
            loader.load_config(str(config_path))

        assert not marker_file.exists(), "Malicious YAML should not create files"

    def test_malicious_config_env_variable_access_blocked(self):
        loader = ConfigLoader()
        config_path = DATA_DIR / 'malicious_env_config.yaml'
        env_dump_file = DATA_DIR / 'env_dump.txt'
        if env_dump_file.exists():
            env_dump_file.unlink()

        with pytest.raises(UnsafeConfigError):
            loader.load_config(str(config_path))

        assert not env_dump_file.exists(), "Malicious YAML should not access environment variables"

    def test_invalid_root_non_mapping(self):
        loader = ConfigLoader()
        content = "- item1\n- item2\n"
        with tempfile.NamedTemporaryFile('w+', suffix='.yaml', delete=False) as tmp:
            tmp.write(content)
            tmp_path = Path(tmp.name)
        try:
            with pytest.raises(InvalidConfigError):
                loader.load_config(str(tmp_path))
        finally:
            tmp_path.unlink(missing_ok=True)

    def test_invalid_key_type(self):
        loader = ConfigLoader()
        content = "123: value\n"
        with tempfile.NamedTemporaryFile('w+', suffix='.yaml', delete=False) as tmp:
            tmp.write(content)
            tmp_path = Path(tmp.name)
        try:
            with pytest.raises(InvalidConfigError):
                loader.load_config(str(tmp_path))
        finally:
            tmp_path.unlink(missing_ok=True)
