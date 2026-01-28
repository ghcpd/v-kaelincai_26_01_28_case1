# YAML Config Parser - Security Vulnerability Demo

## Overview

This project demonstrates a **critical security vulnerability** in YAML configuration parsing using PyYAML 5.3.1. The vulnerability allows arbitrary Python code execution through malicious YAML deserialization.

## Project Structure

```
yaml-config-parser/
├── src/
│   ├── __init__.py
│   └── config_loader.py      # Core module with vulnerability
├── tests/
│   ├── __init__.py
│   └── test_config_loader.py # Test suite demonstrating the issue
├── data/
│   ├── safe_config.yaml      # Normal configuration file
│   ├── malicious_config.yaml # Exploits code execution
│   └── malicious_env_config.yaml # Exploits env access
├── requirements.txt           # Dependencies (vulnerable PyYAML 5.3.1)
├── README.md                  # This file
├── KNOWN_ISSUE.md            # Detailed issue analysis
└── run_tests.bat             # Windows test runner script
```

## Security Issue

**Type**: Dependency Security Vulnerability  
**Severity**: CRITICAL  

The application contains a security vulnerability related to third-party library usage that could allow attackers to compromise the system through crafted input files.

## Prerequisites

- Python 3.7+
- Windows 11
- pip (Python package manager)

## Installation

Install dependencies (includes vulnerable PyYAML 5.3.1):

```bash
pip install -r requirements.txt
```

## Running Tests

### Windows (PowerShell)

```powershell
.\run_tests.bat
```

Or manually:

```powershell
python -m pytest tests/ -v
```

### Expected Results

- ✅ `test_load_safe_config` - PASSES (normal config works)
- ✅ `test_config_file_not_found` - PASSES (error handling works)
- ❌ `test_malicious_config_code_execution` - **FAILS** (demonstrates vulnerability)
- ❌ `test_malicious_config_env_variable_access` - **FAILS** (demonstrates vulnerability)

The failing tests prove that malicious YAML files can execute arbitrary code.

## Vulnerability Demonstration

### Safe Config
```yaml
app_name: MySecureApp
version: 1.0.0
```
✅ Parses normally, no security issues.

### Malicious Config
Certain crafted YAML input can trigger unintended behavior that compromises system security.

## Impact

An attacker who can control YAML input can:
- Execute arbitrary Python code
- Access file system
- Read environment variables and secrets
- Compromise the entire server
- Install backdoors
- Exfiltrate sensitive data

## References

- See [KNOWN_ISSUE.md](KNOWN_ISSUE.md) for detailed analysis

## License

MIT License - For educational purposes only
