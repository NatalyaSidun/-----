#!/bin/bash
# Quick script to activate virtual environment and run the application

SCRIPT_DIR="$( cd "$( dirname "${BASH_SOURCE[0]}" )" && pwd )"
cd "$SCRIPT_DIR"

VENV_NAME="venv_metalrinok"
VENV_PATH="$SCRIPT_DIR/$VENV_NAME"

# Check if virtual environment exists
if [ ! -d "$VENV_PATH" ]; then
    echo "Virtual environment not found!"
    echo "Running setup script first..."
    ./setup.sh
    exit 0
fi

# Activate virtual environment
source "$VENV_PATH/bin/activate"

# Set Qt plugin path for macOS
if [[ "$OSTYPE" == "darwin"* ]]; then
    # Find PyQt5 plugin path in virtual environment
    PYQT5_PLUGIN_PATH=$(python -c "
import site
import os
# Check virtual environment site-packages first
venv_sitepack = os.path.join('$VENV_PATH', 'lib', 'python' + '.'.join(str(v) for v in __import__('sys').version_info[:2]), 'site-packages')
for p in [venv_sitepack] + site.getsitepackages():
    plugin_path = os.path.join(p, 'PyQt5', 'Qt5', 'plugins')
    if os.path.exists(plugin_path):
        print(plugin_path)
        break
" 2>/dev/null)
    
    if [ -n "$PYQT5_PLUGIN_PATH" ]; then
        export QT_PLUGIN_PATH="$PYQT5_PLUGIN_PATH"
        export QT_QPA_PLATFORM_PLUGIN_PATH="$PYQT5_PLUGIN_PATH"
    fi
fi

# Run the application
echo "Starting MetalRinok application..."
python main.py "$@"

# Deactivate when done (though script will exit anyway)
deactivate

