# Secure YAML Configuration Loader

## Overview
This project provides a secure YAML configuration loader that prevents unsafe object construction and code execution when parsing configuration files.

## Security Fix Summary
The loader uses `yaml.safe_load` and validates all data types to allow only safe primitives, lists, and mappings with string keys.

## Installation
```powershell
cd issue_project_fixed
pip install -r requirements.txt
```

## Quick Start
```python
from src.config_loader import ConfigLoader

loader = ConfigLoader()
config = loader.load_config("data/safe_config.yaml")
print(config)
```

## Running Tests
```powershell
python -m pytest tests -v
```

## Project Structure
```
issue_project_fixed/
├── src/        # Secure loader implementation
├── tests/      # Pytest suite
├── data/       # Sample config files
├── README.md
├── SOLUTION.md
├── requirements.txt
└── run_tests.bat
```
