# Fixing Qt Conflicts on macOS with Anaconda

## Problem
When running PyQt5 applications with Anaconda on macOS, you may encounter errors like:
```
Class QMacAutoReleasePoolTracker is implemented in both...
qt.qpa.plugin: Could not load the Qt platform plugin "cocoa"
```

This happens because Anaconda has its own Qt libraries that conflict with PyQt5.

## Solutions

### Solution 1: Use the provided run script (Recommended)

```bash
./run.sh
```

This script automatically sets the correct environment variables.

### Solution 2: Manual environment setup

Before running the application, set these environment variables:

```bash
export QT_PLUGIN_PATH=$(python -c "import site; import os; [print(os.path.join(p, 'PyQt5', 'Qt5', 'plugins')) for p in site.getsitepackages() if os.path.exists(os.path.join(p, 'PyQt5', 'Qt5', 'plugins'))]" | head -n 1)
unset QT_QPA_PLATFORM_PLUGIN_PATH
python main.py
```

### Solution 3: Use a Virtual Environment (Best Practice)

Create an isolated environment without Anaconda's Qt:

```bash
# Create virtual environment
python -m venv venv_metalrinok

# Activate it
source venv_metalrinok/bin/activate  # On macOS/Linux
# or
venv_metalrinok\Scripts\activate  # On Windows

# Install dependencies
pip install -r requirements.txt

# Run application
python main.py
```

### Solution 4: Use PySide6 instead of PyQt5

PySide6 (Qt6) might have fewer conflicts. This would require code changes.

## Current Status

The `main.py` file has been updated to automatically detect and fix Qt paths on macOS, but the startup script (`run.sh`) is the most reliable method.

## Verification

To test if Qt is working:

```bash
python -c "from PyQt5.QtWidgets import QApplication; app = QApplication([]); print('✅ Qt works!'); app.quit()"
```

If this works, your application should work too.

