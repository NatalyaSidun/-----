# Qt Conflict Solution for macOS/Anaconda

## The Problem
Anaconda includes Qt libraries that conflict with PyQt5, causing the application to crash.

## Recommended Solution: Use Virtual Environment

The most reliable solution is to create a clean virtual environment without Anaconda's Qt libraries:

```bash
# Create virtual environment
python -m venv venv_metalrinok

# Activate it
source venv_metalrinok/bin/activate

# Upgrade pip
pip install --upgrade pip

# Install dependencies
pip install -r requirements.txt

# Run application
python main.py
```

## Alternative: Ignore Warnings (If App Still Works)

The warnings about "implemented in both" are often just warnings. Try running the app - it might work despite the warnings:

```bash
python main.py 2>&1 | grep -v "Class.*is implemented in both" | grep -v "objc\["
```

## Alternative: Use System Python (Not Anaconda)

If you have system Python installed:

```bash
/usr/bin/python3 -m venv venv_metalrinok
source venv_metalrinok/bin/activate
pip install -r requirements.txt
python main.py
```

## Current Status

After trying multiple fixes, the virtual environment approach is the most reliable solution for avoiding Qt library conflicts on macOS with Anaconda.

