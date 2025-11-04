#!/bin/bash
# Script to run MetalRinok application with proper Qt environment

# Get the directory where this script is located
SCRIPT_DIR="$( cd "$( dirname "${BASH_SOURCE[0]}" )" && pwd )"
cd "$SCRIPT_DIR"

# Find PyQt5 paths
PYQT5_PLUGIN_PATH=$(python -c "
import site
import os
for p in site.getsitepackages():
    plugin_path = os.path.join(p, 'PyQt5', 'Qt5', 'plugins')
    if os.path.exists(plugin_path):
        print(plugin_path)
        break
" 2>/dev/null)

PYQT5_LIB_PATH=$(python -c "
import site
import os
for p in site.getsitepackages():
    lib_path = os.path.join(p, 'PyQt5', 'Qt5', 'lib')
    if os.path.exists(lib_path):
        print(lib_path)
        break
" 2>/dev/null)

# Set environment variables
if [ -n "$PYQT5_PLUGIN_PATH" ]; then
    export QT_PLUGIN_PATH="$PYQT5_PLUGIN_PATH"
    echo "Using Qt plugins from: $PYQT5_PLUGIN_PATH"
fi

if [ -n "$PYQT5_LIB_PATH" ]; then
    export DYLD_LIBRARY_PATH="$PYQT5_LIB_PATH:${DYLD_LIBRARY_PATH:-}"
    echo "Using Qt libraries from: $PYQT5_LIB_PATH"
fi

# Prevent Anaconda Qt from being used
unset QT_QPA_PLATFORM_PLUGIN_PATH

# Run the application
python main.py "$@"

