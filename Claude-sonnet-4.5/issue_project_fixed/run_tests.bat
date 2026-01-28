@echo off
REM Test execution script for Windows
REM This script runs the full test suite

echo Running test suite...
echo.

python -m pytest tests/ -v

echo.
echo Test execution complete.
pause
