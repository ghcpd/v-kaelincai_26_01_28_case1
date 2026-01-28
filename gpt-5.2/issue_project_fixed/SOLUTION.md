# Solution

## Problem Analysis

The original project parsed YAML using `yaml.load(..., Loader=yaml.Loader)` with an old PyYAML version. This combination allows **unsafe YAML tags** such as `!!python/object/apply` to construct arbitrary Python objects and call functions during deserialization.

Impact:
- Crafted YAML can cause file writes (proof: `data/pwned.txt`)
- Crafted YAML can access environment variables and dump them (proof: `data/env_dump.txt`)

## Root Cause

- Using **unsafe deserialization** API (`yaml.load` with the default/unsafe loader)
- Dependency pinned to a vulnerable/older PyYAML line
- No input validation (document type, size constraints, alias/anchor restrictions)

## Solution Approach

1. **Switch to a safe loader**: parse YAML with a loader derived from `yaml.SafeLoader` so that Python-specific tags are not resolved.
2. **Reject aliases/anchors**: block YAML aliases at the composition stage to reduce entity-expansion style DoS risk.
3. **Validate parsed output**:
   - Require top-level document to be a mapping (`dict`)
   - Treat empty documents as `{}`
4. **Add defensive limits**: enforce a max file size (default 1 MiB, configurable).

## Changes Made

### Code

- `src/config_loader.py`
  - Introduced `ConfigSecurityError` for explicit security rejections.
  - Implemented `_NoAliasSafeLoader` based on `yaml.SafeLoader` that rejects aliases.
  - Replaced unsafe loader usage with safe parsing.
  - Added max file size check and top-level type validation.

### Dependencies

- Updated `requirements.txt`:
  - `PyYAML==6.0.1` (modern version with security fixes; still requires safe API usage)
  - `pytest==7.4.3`

## Testing Strategy

- Ported the original behavioral tests (safe config load and missing file).
- Added security regression tests ensuring:
  - malicious configs are rejected
  - no marker files are created
  - aliases/anchors are rejected
  - non-mapping top-level documents are rejected
  - oversized configs are rejected

Run:

```powershell
cd issue_project_fixed
pip install -r requirements.txt
python -m pytest tests -v
```

## Security Improvements

The fixed loader prevents:
- Arbitrary Python object construction via YAML tags
- Side effects (file creation / env exfiltration) during parsing
- Alias-based expansion attacks

The parser now behaves like a data-only configuration loader (strings/numbers/lists/dicts), which is the expected security boundary for configuration files.
