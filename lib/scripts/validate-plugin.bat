@echo off
REM Plugin validation for Windows.
REM Runs lib\validate-claude-plugin.py, the same check CI runs.
REM Usage: run from the plugin root: lib\scripts\validate-plugin.bat

setlocal

REM Check if Python is installed
python --version >nul 2>&1
if errorlevel 1 (
    echo ERROR: Python is not installed or not in PATH
    echo Please install Python from https://python.org
    exit /b 1
)

if not exist "lib\validate-claude-plugin.py" (
    echo ERROR: Validator not found at lib\validate-claude-plugin.py
    echo Please run this script from the plugin root directory
    exit /b 1
)

REM The validator needs PyYAML
python -c "import yaml" >nul 2>&1
if errorlevel 1 (
    echo Installing PyYAML dependency...
    python -m pip install PyYAML
    if errorlevel 1 (
        echo ERROR: Failed to install PyYAML
        echo Please run: pip install PyYAML
        exit /b 1
    )
)

echo.
echo ========================================
echo  Autonomous Agent Plugin Validation
echo ========================================
echo.

python lib\validate-claude-plugin.py

if errorlevel 1 (
    echo.
    echo Validation FAILED, see the issues above
    exit /b 1
)
echo.
echo Validation PASSED
exit /b 0
