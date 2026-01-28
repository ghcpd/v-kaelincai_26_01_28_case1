# 🛡️ Secure YAML Config Loader (Fixed)

A hardened version of the vulnerable YAML configuration parser. This project demonstrates how to securely load YAML configs using PyYAML while preventing arbitrary code execution and data exfiltration via crafted YAML files.

## 📦 Project Structure
```
issue_project_fixed/
├── src/
│   ├── __init__.py
│   └── config_loader.py        # Secure configuration loader
├── tests/
│   ├── __init__.py
│   └── test_config_loader.py   # Comprehensive functional & security tests
├── data/
│   ├── safe_config.yaml        # Normal configuration file
│   ├── malicious_config.yaml   # Proof-of-exploit payload (code exec attempt)
│   └── malicious_env_config.yaml # Proof-of-exploit payload (env access attempt)
├── requirements.txt            # Updated, secure dependencies
├── README.md                   # This document
├── SOLUTION.md                 # Remediation analysis & details
└── run_tests.bat               # Windows test runner
```

## ✅ Security Fix Summary
- Switched to `yaml.safe_load` to block arbitrary object construction and RCE vectors.
- Added recursive post-parse validation to ensure only plain data types (dict/list/scalars) are accepted.
- Enforced mapping (dict) as the top-level config structure for consistency and safety.
- Updated PyYAML to a patched version (`>=6.0.1,<7.0.0`) addressing CVE-2020-14343 and related issues.
- Strengthened tests to assert that malicious payloads raise `yaml.YAMLError` and do **not** create files or leak environment variables.

## 🚀 Quick Start
```powershell
cd issue_project_fixed
pip install -r requirements.txt
python -m pytest tests -v
```

Or on Windows with the provided script:
```powershell
cd issue_project_fixed
.\run_tests.bat
```

## 🔧 Usage Example
```python
from config_loader import ConfigLoader

loader = ConfigLoader()
config = loader.load_config('data/safe_config.yaml')
print(config['app_name'])  # MySecureApp
```

## 🧪 Tests
- ✅ `test_load_safe_config` — Loads normal YAML config successfully
- ✅ `test_config_file_not_found` — Properly errors for missing files
- ✅ `test_malicious_config_code_execution_blocked` — Blocks RCE payloads
- ✅ `test_malicious_config_env_variable_access_blocked` — Blocks env exfiltration
- ✅ `test_non_mapping_root_rejected` — Enforces dict root
- ✅ `test_disallowed_type_rejected` — Guards against future unsafe tags

## 🔐 Security Considerations
> Only ever parse untrusted YAML with safe loaders. Avoid `yaml.load` with `Loader=yaml.Loader`/`FullLoader` for untrusted inputs. Validate parsed data types to ensure no unexpected objects slip through as the library evolves.

## 📚 References
- [PyYAML Documentation](https://pyyaml.org/wiki/PyYAMLDocumentation)
- [CVE-2020-14343](https://nvd.nist.gov/vuln/detail/CVE-2020-14343)
- [OWASP Deserialization Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Deserialization_Cheat_Sheet.html)
