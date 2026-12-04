#!/bin/bash
# Plugin validation for Linux and macOS.
# Runs lib/validate-claude-plugin.py, the same check CI runs.
# Usage: run from the plugin root: ./lib/scripts/validate-plugin.sh

# Color codes for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

echo -e "${BLUE}========================================"
echo -e " Autonomous Agent Plugin Validation"
echo -e "========================================${NC}"
echo

# Use python3 if it runs, otherwise python
if python3 -c "" &> /dev/null; then
    PYTHON_CMD="python3"
elif python -c "" &> /dev/null; then
    PYTHON_CMD="python"
else
    echo -e "${RED}ERROR: Python is not installed${NC}"
    echo "Please install Python from https://python.org"
    exit 1
fi

if [ ! -f "lib/validate-claude-plugin.py" ]; then
    echo -e "${RED}ERROR: Validator not found at lib/validate-claude-plugin.py${NC}"
    echo "Please run this script from the plugin root directory"
    exit 1
fi

# The validator needs PyYAML
if ! $PYTHON_CMD -c "import yaml" &> /dev/null; then
    echo -e "${YELLOW}Installing PyYAML dependency...${NC}"
    if ! $PYTHON_CMD -m pip install PyYAML; then
        echo -e "${RED}ERROR: Failed to install PyYAML${NC}"
        echo "Please run: pip install PyYAML"
        exit 1
    fi
fi

$PYTHON_CMD lib/validate-claude-plugin.py
VALIDATION_EXIT_CODE=$?

echo
if [ $VALIDATION_EXIT_CODE -eq 0 ]; then
    echo -e "${GREEN}Validation PASSED${NC}"
else
    echo -e "${RED}Validation FAILED, see the issues above${NC}"
fi
exit $VALIDATION_EXIT_CODE
