@echo off
setlocal enableextensions enabledelayedexpansion

REM Navigate to the script's directory (project root)
pushd %~dp0

python -m pytest tests -v
set EXITCODE=%ERRORLEVEL%

popd
exit /b %EXITCODE%
