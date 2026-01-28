"""
Test suite for ConfigLoader module.

These tests verify the security fix and ensure malicious YAML files
cannot execute arbitrary code.
"""

import pytest
import os
import sys
import yaml
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent.parent / 'src'))

from config_loader import ConfigLoader


class TestConfigLoader:
    """Test cases for ConfigLoader class."""
    
    def test_load_safe_config(self):
        """Test loading a safe, normal configuration file."""
        loader = ConfigLoader()
        config_path = Path(__file__).parent.parent / 'data' / 'safe_config.yaml'
        
        config = loader.load_config(str(config_path))
        
        assert config is not None
        assert config['app_name'] == 'MySecureApp'
        assert config['version'] == '1.0.0'
        assert loader.validate_config() is True
    
    def test_config_file_not_found(self):
        """Test handling of missing configuration file."""
        loader = ConfigLoader()
        
        with pytest.raises(FileNotFoundError):
            loader.load_config('nonexistent_config.yaml')
    
    def test_malicious_config_code_execution(self):
        """
        SECURITY TEST: Verifies that malicious YAML cannot execute code.
        
        This test ensures that YAML with malicious Python object tags
        is safely rejected and does NOT execute arbitrary code.
        
        EXPECTED: Should NOT execute code, should safely parse or reject
        ACTUAL (FIXED): Code is NOT executed, malicious tags are ignored
        """
        loader = ConfigLoader()
        config_path = Path(__file__).parent.parent / 'data' / 'malicious_config.yaml'
        marker_file = Path(__file__).parent.parent / 'data' / 'pwned.txt'
        
        # Clean up any existing marker file from previous vulnerable runs
        if marker_file.exists():
            marker_file.unlink()
        
        # Load config with malicious YAML tags
        # With safe_load(), malicious tags are ignored and no code executes
        try:
            config = loader.load_config(str(config_path))
        except yaml.YAMLError:
            # It's acceptable to raise an error for malformed YAML
            pass
        
        # ASSERTION: The marker file should NOT exist (safe behavior)
        # This test now PASSES because safe_load() prevents code execution
        assert not marker_file.exists(), \
            "SECURITY VULNERABILITY: Malicious YAML executed arbitrary code!"
        
        # Cleanup (just in case)
        if marker_file.exists():
            marker_file.unlink()
    
    def test_malicious_config_env_variable_access(self):
        """
        SECURITY TEST: Verifies that malicious YAML cannot access system environment.
        
        This test ensures that YAML attempting to access environment variables
        through Python object deserialization is safely rejected.
        
        EXPECTED: Should NOT execute code or access environment
        ACTUAL (FIXED): Cannot access environment, malicious code not executed
        """
        loader = ConfigLoader()
        config_path = Path(__file__).parent.parent / 'data' / 'malicious_env_config.yaml'
        env_dump_file = Path(__file__).parent.parent / 'data' / 'env_dump.txt'
        
        # Clean up any existing dump file from previous vulnerable runs
        if env_dump_file.exists():
            env_dump_file.unlink()
        
        # Load config with malicious environment access attempt
        # With safe_load(), this cannot access environment variables
        try:
            config = loader.load_config(str(config_path))
        except yaml.YAMLError:
            # It's acceptable to raise an error for malformed YAML
            pass
        
        # ASSERTION: The env dump file should NOT exist (safe behavior)
        # This test now PASSES because safe_load() prevents code execution
        assert not env_dump_file.exists(), \
            "SECURITY VULNERABILITY: Malicious YAML accessed environment variables!"
        
        # Cleanup (just in case)
        if env_dump_file.exists():
            env_dump_file.unlink()
    
    def test_config_with_nested_structures(self):
        """Test loading configuration with nested dictionaries and lists."""
        loader = ConfigLoader()
        config_path = Path(__file__).parent.parent / 'data' / 'safe_config.yaml'
        
        config = loader.load_config(str(config_path))
        
        # Test nested dictionary
        assert 'settings' in config
        assert config['settings']['debug'] is False
        assert config['settings']['log_level'] == 'INFO'
        
        # Test list
        assert 'features' in config
        assert isinstance(config['features'], list)
        assert 'authentication' in config['features']
    
    def test_get_value_method(self):
        """Test the get_value method for retrieving config values."""
        loader = ConfigLoader()
        config_path = Path(__file__).parent.parent / 'data' / 'safe_config.yaml'
        
        loader.load_config(str(config_path))
        
        # Test getting existing value
        assert loader.get_value('app_name') == 'MySecureApp'
        
        # Test getting non-existent value with default
        assert loader.get_value('nonexistent_key', 'default_value') == 'default_value'
        
        # Test getting non-existent value without default
        assert loader.get_value('nonexistent_key') is None
    
    def test_validate_config_method(self):
        """Test the validate_config method."""
        loader = ConfigLoader()
        
        # Test with valid config
        config_path = Path(__file__).parent.parent / 'data' / 'safe_config.yaml'
        loader.load_config(str(config_path))
        assert loader.validate_config() is True
        
        # Test with incomplete config (missing required keys)
        loader.config = {'app_name': 'TestApp'}  # missing 'version'
        assert loader.validate_config() is False
        
        # Test with empty config
        loader.config = {}
        assert loader.validate_config() is False
    
    def test_yaml_error_handling(self):
        """Test handling of malformed YAML files."""
        loader = ConfigLoader()
        
        # Create a temporary malformed YAML file
        malformed_path = Path(__file__).parent.parent / 'data' / 'malformed_temp.yaml'
        
        try:
            with open(malformed_path, 'w', encoding='utf-8') as f:
                f.write("invalid: yaml: content:\n  - missing\n  proper: indentation")
            
            # Should raise YAMLError for malformed content
            with pytest.raises(yaml.YAMLError):
                loader.load_config(str(malformed_path))
        finally:
            # Cleanup
            if malformed_path.exists():
                malformed_path.unlink()
    
    def test_non_dict_yaml_file(self):
        """Test handling of YAML files that don't contain a dictionary."""
        loader = ConfigLoader()
        
        # Create a temporary YAML file with a list instead of dict
        list_yaml_path = Path(__file__).parent.parent / 'data' / 'list_temp.yaml'
        
        try:
            with open(list_yaml_path, 'w', encoding='utf-8') as f:
                f.write("- item1\n- item2\n- item3")
            
            # Should raise ValueError for non-dict format
            with pytest.raises(ValueError, match="Expected a dictionary"):
                loader.load_config(str(list_yaml_path))
        finally:
            # Cleanup
            if list_yaml_path.exists():
                list_yaml_path.unlink()
