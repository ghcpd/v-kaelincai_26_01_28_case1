# issue_project_fixed

Secure YAML configuration loader example.

## Overview

This project provides a `ConfigLoader` class that loads application configuration from YAML files while preventing unsafe YAML features (like arbitrary Python object construction).

## Security Fix Summary

- Uses a restricted loader based on `yaml.SafeLoader` (no `yaml.load(..., Loader=yaml.Loader)`)
- Rejects YAML aliases/anchors to reduce entity-expansion DoS risk
- Validates that the top-level YAML document is a mapping (dictionary)
- Applies a maximum file size limit

## Install

```powershell
cd issue_project_fixed
pip install -r requirements.txt
```

## Quick Start

```python
from config_loader import ConfigLoader

loader = ConfigLoader()
config = loader.load_config("data/safe_config.yaml")
print(config["app_name"])
```

## Run Tests (Windows)

```powershell
cd issue_project_fixed
python -m pytest tests -v
```

Or:

```powershell
cd issue_project_fixed
.\run_tests.bat
```

## Project Structure

- `src/` - implementation
- `tests/` - pytest suite
- `data/` - sample safe and malicious YAML files
