"""
Configuration loader module for parsing YAML config files.

This module provides functionality to load and parse configuration files
in YAML format for the application.
"""

import yaml
import os


class ConfigLoader:
    """Handles loading and parsing of YAML configuration files."""
    
    def __init__(self):
        self.config = {}
    
    def load_config(self, config_path):
        """
        Load configuration from a YAML file.
        
        Args:
            config_path (str): Path to the YAML configuration file
            
        Returns:
            dict: Parsed configuration dictionary
            
        Raises:
            FileNotFoundError: If config file doesn't exist
            yaml.YAMLError: If YAML parsing fails
        """
        if not os.path.exists(config_path):
            raise FileNotFoundError(f"Config file not found: {config_path}")
        
        with open(config_path, 'r', encoding='utf-8') as f:
            # SECURITY ISSUE: Using unsafe yaml.load() with Loader parameter
            # This allows arbitrary Python object deserialization
            self.config = yaml.load(f, Loader=yaml.Loader)
        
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
