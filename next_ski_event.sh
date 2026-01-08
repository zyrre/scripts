#!/bin/bash
# Bash script to find the next upcoming Skidskytte or Längdskidor event
# Handles Python dependencies automatically

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

# Find the best Python 3 executable
find_python() {
    # Try different Python commands in order of preference
    for cmd in python3 python3.12 python3.11 python3.10 python3.9 python; do
        if command -v "$cmd" &>/dev/null; then
            # Check if it's actually Python 3
            if "$cmd" -c "import sys; sys.exit(0 if sys.version_info >= (3, 6) else 1)" 2>/dev/null; then
                echo "$cmd"
                return 0
            fi
        fi
    done
    return 1
}

# Get Python command
PYTHON_CMD=$(find_python)
if [ -z "$PYTHON_CMD" ]; then
    echo "Error: Python 3 not found" >&2
    exit 1
fi

# Function to check if a Python module is installed
check_python_module() {
    "$PYTHON_CMD" -c "import $1" 2>/dev/null
    return $?
}

# Function to install missing dependencies
install_dependencies() {
    echo "Installing required Python packages..." >&2

    # Try different installation methods
    # First try with --user flag (works in most environments)
    "$PYTHON_CMD" -m pip install --user requests beautifulsoup4 2>/dev/null && return 0

    # Try without --user
    "$PYTHON_CMD" -m pip install requests beautifulsoup4 2>/dev/null && return 0

    # Try with pip3 command
    if command -v pip3 &>/dev/null; then
        pip3 install --user requests beautifulsoup4 2>/dev/null && return 0
        pip3 install requests beautifulsoup4 2>/dev/null && return 0
    fi

    return 1
}

# Check if Python script exists
if [ ! -f "$SCRIPT_DIR/next_ski_event.py" ]; then
    echo "Error: next_ski_event.py not found" >&2
    exit 1
fi

# Check for required Python modules
if ! check_python_module "bs4" || ! check_python_module "requests"; then
    # Try to install dependencies
    if install_dependencies; then
        # Verify installation worked
        if ! check_python_module "bs4" || ! check_python_module "requests"; then
            echo "Error: Failed to install required Python packages" >&2
            echo "Please run: $PYTHON_CMD -m pip install --user requests beautifulsoup4" >&2
            exit 1
        fi
    else
        echo "Error: Required Python packages not installed" >&2
        echo "Please run: $PYTHON_CMD -m pip install --user requests beautifulsoup4" >&2
        exit 1
    fi
fi

# Run the Python script
exec "$PYTHON_CMD" "$SCRIPT_DIR/next_ski_event.py" "$@"
