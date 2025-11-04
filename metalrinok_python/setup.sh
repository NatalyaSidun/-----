#!/bin/bash
# MetalRinok Python Application Setup Script
# Automatically creates virtual environment and installs dependencies

set -e  # Exit on error

# Colors for output
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
RED='\033[0;31m'
NC='\033[0m' # No Color

echo -e "${GREEN}========================================${NC}"
echo -e "${GREEN}MetalRinok Python Setup${NC}"
echo -e "${GREEN}========================================${NC}"
echo ""

# Get script directory
SCRIPT_DIR="$( cd "$( dirname "${BASH_SOURCE[0]}" )" && pwd )"
cd "$SCRIPT_DIR"

VENV_NAME="venv_metalrinok"
VENV_PATH="$SCRIPT_DIR/$VENV_NAME"

# Check if virtual environment already exists
if [ -d "$VENV_PATH" ]; then
    echo -e "${YELLOW}Virtual environment '$VENV_NAME' already exists.${NC}"
    read -p "Do you want to remove it and create a new one? (y/n): " -n 1 -r
    echo
    if [[ $REPLY =~ ^[Yy]$ ]]; then
        echo "Removing existing virtual environment..."
        rm -rf "$VENV_PATH"
    else
        echo "Keeping existing virtual environment."
        echo -e "${GREEN}To activate: source $VENV_NAME/bin/activate${NC}"
        echo -e "${GREEN}To run app: python main.py${NC}"
        exit 0
    fi
fi

# Check Python version
echo "Checking Python version..."
PYTHON_VERSION=$(python --version 2>&1 | awk '{print $2}')
echo "Found Python $PYTHON_VERSION"

# Check if Python 3.8+
PYTHON_MAJOR=$(echo $PYTHON_VERSION | cut -d. -f1)
PYTHON_MINOR=$(echo $PYTHON_VERSION | cut -d. -f2)

if [ "$PYTHON_MAJOR" -lt 3 ] || ([ "$PYTHON_MAJOR" -eq 3 ] && [ "$PYTHON_MINOR" -lt 8 ]); then
    echo -e "${RED}Error: Python 3.8 or higher is required. Found Python $PYTHON_VERSION${NC}"
    exit 1
fi

# Create virtual environment
echo ""
echo "Creating virtual environment..."
python -m venv "$VENV_NAME"

# Activate virtual environment
echo "Activating virtual environment..."
source "$VENV_NAME/bin/activate"

# Upgrade pip
echo "Upgrading pip..."
pip install --upgrade pip --quiet

# Install dependencies
echo "Installing dependencies from requirements.txt..."
if [ -f "requirements.txt" ]; then
    pip install -r requirements.txt
else
    echo -e "${RED}Error: requirements.txt not found!${NC}"
    exit 1
fi

# Check config.ini
echo ""
if [ -f "config.ini" ]; then
    echo -e "${GREEN}✓ config.ini found${NC}"
    # Check if password is empty
    if grep -q "^Password=$" config.ini; then
        echo -e "${YELLOW}⚠ Warning: Database password is empty in config.ini${NC}"
        echo "   Please edit config.ini and add your database password."
    fi
else
    echo -e "${YELLOW}⚠ Warning: config.ini not found${NC}"
    echo "   Creating default config.ini..."
    cat > config.ini << EOF
[Options]
Server=localhost
Port=3306
Database=diplom
UID=root
Password=
EOF
    echo -e "${YELLOW}   Please edit config.ini with your database settings${NC}"
fi

# Test PyQt5 import
echo ""
echo "Testing PyQt5 installation..."
if python -c "from PyQt5.QtWidgets import QApplication; print('PyQt5 OK')" 2>/dev/null; then
    echo -e "${GREEN}✓ PyQt5 installed successfully${NC}"
else
    echo -e "${RED}✗ PyQt5 test failed${NC}"
    echo "   This might be due to Qt library conflicts."
    echo "   Try running the app anyway - it might work."
fi

# Summary
echo ""
echo -e "${GREEN}========================================${NC}"
echo -e "${GREEN}Setup Complete!${NC}"
echo -e "${GREEN}========================================${NC}"
echo ""
echo "To use the application:"
echo ""
echo "  1. Activate virtual environment:"
echo -e "     ${YELLOW}source $VENV_NAME/bin/activate${NC}"
echo ""
echo "  2. Run the application:"
echo -e "     ${YELLOW}python main.py${NC}"
echo ""
echo "  3. When done, deactivate:"
echo -e "     ${YELLOW}deactivate${NC}"
echo ""
echo -e "${GREEN}Setup script finished!${NC}"

