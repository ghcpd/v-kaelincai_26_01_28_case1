# SOLUTION

## Problem Analysis
- Vulnerability: Unsafe YAML deserialization (`yaml.load` with `yaml.Loader`) allowed `!!python/object/apply` to execute code
- Impact: Arbitrary file writes and environment variable exfiltration via malicious YAML

## Root Cause
- Using `yaml.load(..., Loader=yaml.Loader)` with PyYAML 5.3.1 (vulnerable)
- No validation of deserialized types or structure

## Solution Approach
- Replace unsafe parsing with `yaml.safe_load` (SafeLoader)
- Enforce JSON-like allowed types recursively (dict/list/scalars)
- Normalize empty configs to `{}` and require dict root
- Introduce explicit exceptions: `UnsafeConfigError`, `InvalidConfigError`
- Upgrade dependency to `PyYAML==6.0.1`

## Changes Made
- **Code**: `src/config_loader.py`
  - Safe parsing, type validation, custom exceptions, required keys support
- **Tests**: `tests/test_config_loader.py`
  - Expect unsafe configs to raise `UnsafeConfigError`
  - Ensure malicious files/env dumps are **not** created
  - Added edge cases for non-mapping root and invalid key types
- **Data**: Copied safe and malicious YAML samples for regression
- **Deps**: `requirements.txt` updated to `PyYAML==6.0.1`, `pytest==7.4.3`

## Testing Strategy
- `python -m pytest tests -v`
- Cases: safe load, missing file, malicious code/env configs blocked, invalid structures

## Security Improvements
- No object construction via YAML tags
- Strict type whitelist prevents deserialization of unexpected objects
- Clear failure modes with dedicated exceptions
- Backward-compatible for legitimate safe configs
