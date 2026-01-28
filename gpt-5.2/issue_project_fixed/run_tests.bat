@echo off
setlocal
python -m pytest tests -v
exit /b %ERRORLEVEL%
