"""
Test suite for ConfigLoader module.

These tests demonstrate the security vulnerability in the YAML parsing.
Test cases marked with SECURITY will fail/demonstrate the vulnerability.
"""

import pytest
import os
import sys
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
        SECURITY TEST: Demonstrates arbitrary code execution vulnerability.
        
        This test shows that malicious YAML can execute arbitrary Python code.
        The malicious config creates a file as proof of code execution.
        
        EXPECTED: Should NOT execute code, should safely parse or reject
        ACTUAL: Code IS executed, file IS created (security vulnerability)
        """
        loader = ConfigLoader()
        config_path = Path(__file__).parent.parent / 'data' / 'malicious_config.yaml'
        marker_file = Path(__file__).parent.parent / 'data' / 'pwned.txt'
        
        # Clean up any existing marker file
        if marker_file.exists():
            marker_file.unlink()
        
        # Load malicious config
        config = loader.load_config(str(config_path))
        
        # ASSERTION: The marker file should NOT exist (safe behavior)
        # But it WILL exist due to the vulnerability
        assert not marker_file.exists(), \
            "SECURITY VULNERABILITY: Malicious YAML executed arbitrary code!"
        
        # Cleanup
        if marker_file.exists():
            marker_file.unlink()
    
    def test_malicious_config_env_variable_access(self):
        """
        SECURITY TEST: Demonstrates ability to access system environment.
        
        This test shows that malicious YAML can access environment variables
        and system information through arbitrary code execution.
        
        EXPECTED: Should NOT execute code or access environment
        ACTUAL: Can access and expose environment variables
        """
        loader = ConfigLoader()
        config_path = Path(__file__).parent.parent / 'data' / 'malicious_env_config.yaml'
        env_dump_file = Path(__file__).parent.parent / 'data' / 'env_dump.txt'
        
        # Clean up any existing dump file
        if env_dump_file.exists():
            env_dump_file.unlink()
        
        # Load malicious config that dumps environment
        config = loader.load_config(str(config_path))
        
        # ASSERTION: The env dump file should NOT exist (safe behavior)
        # But it WILL exist due to the vulnerability
        assert not env_dump_file.exists(), \
            "SECURITY VULNERABILITY: Malicious YAML accessed environment variables!"
        
        # Cleanup
        if env_dump_file.exists():
            env_dump_file.unlink()
