# issue_project_fixed

Secure YAML configuration loader hardened against unsafe deserialization.

## Overview
- Provides `ConfigLoader` to parse YAML configs safely
- Blocks arbitrary code execution (PyYAML unsafe load vulnerability)
- Validates structure and types (JSON-like dict/list/scalars only)

## Security Fix Summary
- Uses `yaml.safe_load` (SafeLoader) instead of `yaml.load` with `Loader`
- Rejects unknown YAML tags and disallowed types
- Raises `UnsafeConfigError` and `InvalidConfigError` for unsafe or invalid configs

## Installation
```
pip install -r requirements.txt
```

## Quick Start
```python
from config_loader import ConfigLoader

loader = ConfigLoader()
config = loader.load_config('data/safe_config.yaml')
print(config['app_name'])
```

## Running Tests
```
python -m pytest tests -v
```

## Project Structure
```
issue_project_fixed/
├── src/
│   ├── __init__.py
│   └── config_loader.py
├── tests/
│   ├── __init__.py
│   └── test_config_loader.py
├── data/
│   ├── safe_config.yaml
│   ├── malicious_config.yaml
│   └── malicious_env_config.yaml
├── requirements.txt
├── README.md
├── SOLUTION.md
└── run_tests.bat
```

## Notes
- Use relative paths to configs
- Safe configs remain compatible; malicious configs are rejected
