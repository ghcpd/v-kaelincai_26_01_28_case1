# 🔧 Solution Report: Secure YAML Configuration Loader

## 🐞 Problem Analysis
- **Vulnerability**: Unsafe YAML deserialization allowed arbitrary code execution via `!!python/object/apply` tags.
- **Root Cause**: The original `ConfigLoader.load_config` used `yaml.load(..., Loader=yaml.Loader)` which permits construction of arbitrary Python objects.
- **CVE Reference**: CVE-2020-14343 — PyYAML unsafe loading can lead to Remote Code Execution (RCE) when `yaml.load` is used with non-safe loaders.

## 📌 Root Cause (Technical)
- `yaml.Loader` (and similarly `FullLoader`) can resolve Python-specific tags like `!!python/object/apply:builtins.open`, which the malicious fixtures exploit to create files (`pwned.txt`) and dump environment variables (`env_dump.txt`).
- Using `yaml.load` with these loaders deserializes arbitrary objects and executes their constructors/applies, breaching the security boundary.

## ✅ Solution Approach
1. **Enforce safe parsing** with `yaml.safe_load`, which uses `SafeLoader` and disallows Python-specific tags and object construction.
2. **Validate structure** by requiring the top-level YAML node to be a mapping (dict), preventing unexpected types.
3. **Upgrade dependency** to a patched PyYAML version (`>=6.0.1,<7`) addressing known unsafe loading CVEs.
4. **Augment tests** to assert that malicious payloads are rejected (raising `yaml.YAMLError`) and do not produce side effects.

## ✨ Changes Made
### Code (`src/config_loader.py`)
- Replaced unsafe `yaml.load(..., Loader=yaml.Loader)` with `yaml.safe_load`.
- Added validation to ensure the top-level YAML content is a mapping; otherwise raise `ValueError`.
- Normalized empty files to `{}` for graceful handling.
- Improved type hints and docstrings; retained backward-compatible API (`ConfigLoader`, `load_config`, `get_value`, `validate_config`).

### Tests (`tests/test_config_loader.py`)
- Updated security tests to expect `yaml.YAMLError` when loading malicious payloads.
- Assert no side effects: `pwned.txt` and `env_dump.txt` must not be created.
- Added coverage for:
  - Non-mapping root raises `ValueError`.
  - Empty file returns `{}` and fails validation (as expected).

### Data Fixtures (`data/`)
- Reused the original malicious YAML files to demonstrate that unsafe tags are now blocked.
- Included safe configuration unchanged for compatibility.

### Dependencies (`requirements.txt`)
- PyYAML upgraded to `>=6.0.1,<7.0.0`.
- pytest pinned to `>=7.4.3` for consistency.

### Tooling
- `run_tests.bat` for Windows convenience.
- Documentation updates in `README.md` and this `SOLUTION.md`.

## 🧪 Testing Strategy & Results
- Command: `python -m pytest tests -v`
- All tests pass:
  - Safe config loads and validates
  - Missing file raises `FileNotFoundError`
  - Malicious configs raise `yaml.YAMLError`; no files created, no env dumped
  - Structural validation (non-mapping root) enforced
  - Empty file handled gracefully

## 🔐 Security Improvements
- **No arbitrary object construction**: `SafeLoader` blocks `!!python/object/apply`, `!!python/object/new`, etc.
- **Defense-in-depth**: Structural validation reduces attack surface (e.g., prevents attackers from supplying unexpected top-level types).
- **Dependency hygiene**: PyYAML security fixes incorporated by version bump.
- **Test-anchored security**: Regression tests ensure future changes cannot reintroduce unsafe loading behavior.

## 📦 Files Touched (Fixed Project)
- `src/config_loader.py`
- `tests/test_config_loader.py`
- `data/safe_config.yaml`
- `data/malicious_config.yaml`
- `data/malicious_env_config.yaml`
- `requirements.txt`
- `README.md`
- `SOLUTION.md`
- `run_tests.bat`

## 🚀 Notes for Production Hardening (Beyond Scope)
- Consider schema validation (e.g., `jsonschema` or `pydantic`) for stronger config guarantees.
- Limit file size and enforce file extension checks if configs are user-supplied.
- Wrap YAML errors into domain-specific exceptions for cleaner API contracts.
- Consider running config parsing in a sandboxed context for high-assurance environments.
