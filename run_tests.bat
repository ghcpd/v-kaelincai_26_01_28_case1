@echo off
REM Test runner script for YAML Config Parser Security Demo
REM This script runs pytest to demonstrate the security vulnerability

echo ========================================
echo YAML Config Parser - Security Test Suite
echo ========================================
echo.
echo Running tests to demonstrate PyYAML deserialization vulnerability...
echo Expected: 2 tests will FAIL (demonstrating the security issue)
echo.

python -m pytest tests/ -v --tb=short

echo.
echo ========================================
echo Test run complete!
echo.
echo If tests FAILED with security assertions:
echo   - This confirms the vulnerability exists
echo   - Check data/pwned.txt or data/env_dump.txt for proof of code execution
echo   - See KNOWN_ISSUE.md for detailed analysis and fix guidance
echo.
echo ========================================

pause
