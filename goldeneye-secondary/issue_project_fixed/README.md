# ✅ Secure YAML Config Loader

A hardened version of the YAML configuration loader that eliminates the critical unsafe deserialization vulnerability present in the original project.

## 🔒 Security Fix Summary
- Switched to `yaml.safe_load` to block arbitrary object construction and code execution.
- Validates top-level YAML is a mapping (dict) to enforce expected structure.
- Upgraded PyYAML to a secure version (`>=6.0.1,<7`).
- Added tests ensuring malicious payloads cannot create files or access environment variables.

## 📁 Project Structure
```
issue_project_fixed/
├── src/
│   ├── __init__.py
│   └── config_loader.py      # Secure configuration loader
├── tests/
│   ├── __init__.py
│   └── test_config_loader.py # Comprehensive & security-focused tests
├── data/
│   ├── safe_config.yaml      # Legitimate configuration
│   ├── malicious_config.yaml # Attempts file creation (blocked)
│   └── malicious_env_config.yaml # Attempts env access (blocked)
├── requirements.txt          # Updated dependencies
├── README.md                 # This file
├── SOLUTION.md               # Detailed fix explanation
└── run_tests.bat             # Windows test runner
```

## 🚀 Quick Start
```powershell
cd issue_project_fixed
pip install -r requirements.txt
python -m pytest tests -v
```

## ✅ Expected Test Outcomes
- ✅ `test_load_safe_config` — Safe config loads and validates
- ✅ `test_config_file_not_found` — Missing files raise `FileNotFoundError`
- ✅ `test_malicious_config_code_execution_blocked` — Unsafe tags raise `yaml.YAMLError`, no file created
- ✅ `test_malicious_config_env_variable_access_blocked` — Unsafe tags raise `yaml.YAMLError`, no env dumped
- ✅ Additional validation tests for non-mapping roots and empty files

## 🛡️ Key Security Practices Implemented
- **Safe loader**: `yaml.safe_load` prevents `!!python/object/apply` exploitation
- **Input validation**: Ensures config file exists and is a file; enforces mapping root
- **Dependency hygiene**: Upgraded PyYAML to patched version addressing CVE-2020-14343

## 📚 Notes
- This project avoids modifying the original vulnerable `issue_project/` directory.
- All paths are relative; no absolute paths are used in code or tests.

For deeper analysis and rationale, see [`SOLUTION.md`](SOLUTION.md).
