"""
Configuration loader module for parsing YAML config files.

This module provides functionality to load and parse configuration files
in YAML format for the application.

SECURITY: This implementation uses yaml.safe_load() to prevent arbitrary
code execution vulnerabilities that exist with yaml.load() and unsafe loaders.
"""

import yaml
import os


class ConfigLoader:
    """
    Handles loading and parsing of YAML configuration files.
    
    This class uses PyYAML's safe_load() method which only constructs
    simple Python objects (strings, lists, dicts, numbers, etc.) and
    does NOT allow arbitrary Python object deserialization.
    
    Security Features:
    - Uses yaml.safe_load() instead of yaml.load()
    - Prevents arbitrary code execution
    - Prevents access to Python objects and functions
    - Only allows standard YAML data types
    """
    
    def __init__(self):
        """Initialize the ConfigLoader with an empty configuration."""
        self.config = {}
    
    def load_config(self, config_path):
        """
        Load configuration from a YAML file using secure parsing.
        
        This method uses yaml.safe_load() which only constructs simple
        Python objects and is safe from arbitrary code execution attacks.
        
        Args:
            config_path (str): Path to the YAML configuration file
            
        Returns:
            dict: Parsed configuration dictionary
            
        Raises:
            FileNotFoundError: If config file doesn't exist
            yaml.YAMLError: If YAML parsing fails
            ValueError: If the YAML file doesn't contain a valid configuration
        """
        if not os.path.exists(config_path):
            raise FileNotFoundError(f"Config file not found: {config_path}")
        
        try:
            with open(config_path, 'r', encoding='utf-8') as f:
                # SECURITY FIX: Using safe_load() instead of load()
                # safe_load() only constructs simple Python objects and
                # prevents arbitrary code execution through YAML deserialization
                loaded_data = yaml.safe_load(f)
                
                # Validate that we got a dictionary (expected config format)
                if not isinstance(loaded_data, dict):
                    raise ValueError(
                        f"Invalid configuration format. Expected a dictionary, "
                        f"got {type(loaded_data).__name__}"
                    )
                
                self.config = loaded_data
                
        except yaml.YAMLError as e:
            raise yaml.YAMLError(f"Error parsing YAML file: {e}")
        
        return self.config
    
    def get_value(self, key, default=None):
        """
        Get a configuration value by key.
        
        Args:
            key (str): Configuration key
            default: Default value if key not found
            
        Returns:
            Configuration value or default
        """
        return self.config.get(key, default)
    
    def validate_config(self):
        """
        Validate that required configuration keys are present.
        
        Returns:
            bool: True if config is valid, False otherwise
        """
        required_keys = ['app_name', 'version']
        return all(key in self.config for key in required_keys)
