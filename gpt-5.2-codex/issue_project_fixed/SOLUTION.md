# Solution

## Problem Analysis
The original YAML loader allowed unsafe object construction, enabling crafted YAML files to execute system commands or access environment data during parsing.

## Root Cause
Using unsafe YAML loading (such as `yaml.load` with default or unsafe loaders) permits tags like `!!python/object/apply`, which can execute code or access sensitive data.

## Solution Approach
- Switched to `yaml.safe_load` to prevent object instantiation.
- Added strict recursive validation to allow only safe scalar types, lists, and dictionaries with string keys.
- Added tests to confirm malicious files are rejected and no side effects occur.

## Changes Made
- Added secure loader in `src/config_loader.py`.
- Implemented input validation and safe error handling.
- Added test cases for malicious inputs and edge conditions.
- Updated dependencies in `requirements.txt`.

## Testing Strategy
- Verified normal configuration loading works.
- Confirmed invalid paths raise `FileNotFoundError`.
- Ensured malicious YAML files are rejected with `ValueError` and no side effects.
- Added a test for non-mapping top-level YAML.

## Security Improvements
- Safe parsing via `yaml.safe_load`.
- Explicit type validation to prevent unexpected or unsafe objects.
- Clear error messages for invalid or unsafe configuration content.
