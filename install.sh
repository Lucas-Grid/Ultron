#!/bin/bash
# Ultron Installer for Linux/macOS
# Usage: curl -fsSL https://raw.githubusercontent.com/.../install.sh | bash
# Or: bash install.sh

set -e

INSTALL_DIR="${INSTALL_DIR:-$HOME/Ultron}"
PYTHON_VERSION="${PYTHON_VERSION:-3.11}"
ADD_TO_PATH="${ADD_TO_PATH:-true}"

echo "======================================"
echo "  Ultron Installer"
echo "======================================"
echo ""

# Check Python
echo "[1/5] Checking Python installation..."
if command -v python3 &> /dev/null; then
    PYTHON_CMD=python3
elif command -v python &> /dev/null; then
    PYTHON_CMD=python
else
    echo "  ERROR: Python not found. Please install Python 3.11+"
    exit 1
fi

PYTHON_VERSION_STR=$($PYTHON_CMD --version 2>&1)
echo "  Found: $PYTHON_VERSION_STR"

# Check git
if ! command -v git &> /dev/null; then
    echo "  ERROR: git not found. Please install git."
    exit 1
fi

# Create install directory
echo "[2/5] Creating install directory: $INSTALL_DIR"
mkdir -p "$INSTALL_DIR"
cd "$INSTALL_DIR"

# Clone or update repository
echo "[3/5] Installing Ultron..."
REPO_URL="https://github.com/Lucas-Grid/Ultron.git"
HAVE_REPO=false

if [ -d ".git" ]; then
    echo "  Updating existing installation..."
    git remote set-url origin "$REPO_URL" 2>/dev/null || true
    if git pull --quiet 2>/dev/null; then
        HAVE_REPO=true
        echo "  Updated from $REPO_URL"
    fi
fi

if [ "$HAVE_REPO" = "false" ]; then
    echo "  Cloning repository..."
    TMP=".ultron_clone_tmp"
    rm -rf "$TMP"
    if git clone "$REPO_URL" "$TMP" --quiet 2>/dev/null; then
        # Move contents (incl. .git) into INSTALL_DIR
        shopt -s dotglob
        mv "$TMP"/* "$INSTALL_DIR"/ 2>/dev/null || true
        shopt -u dotglob
        rm -rf "$TMP"
        HAVE_REPO=true
        echo "  Cloned from $REPO_URL"
    else
        echo "  NOTE: Git clone failed. Checking for existing source..."
        if [ -f "pyproject.toml" ]; then
            HAVE_REPO=true
        else
            echo "  ERROR: No source code and clone failed. Check network and retry."
            exit 1
        fi
    fi
fi

# Create virtual environment
echo "[4/5] Setting up virtual environment..."
if [ ! -d "venv" ]; then
    $PYTHON_CMD -m venv venv
    echo "  Created venv"
else
    echo "  Venv exists"
fi

# Activate and install dependencies
echo "  Installing dependencies..."
source venv/bin/activate
pip install -e ".[dev]" --quiet --upgrade pip > /dev/null 2>&1

# Create .env template
if [ ! -f ".ultron/.env" ]; then
    mkdir -p .ultron
    cat > .ultron/.env << 'EOF'
# Ultron Configuration
NVIDIA_API_KEY=your_api_key_here
# ANTHROPIC_API_KEY=
# OPENAI_API_KEY=
EOF
    echo "  Created .ultron/.env template - EDIT THIS FILE WITH YOUR API KEYS"
fi

# Add to PATH (optional)
if [ "$ADD_TO_PATH" = "true" ]; then
    echo "[5/5] Adding Ultron to PATH..."
    ULTRON_PATH="$INSTALL_DIR/venv/bin"
    
    # Detect shell
    SHELL_RC=""
    if [[ "$SHELL" == *"zsh"* ]]; then
        SHELL_RC="$HOME/.zshrc"
    elif [[ "$SHELL" == *"bash"* ]]; then
        if [ -f "$HOME/.bashrc" ]; then
            SHELL_RC="$HOME/.bashrc"
        elif [ -f "$HOME/.bash_profile" ]; then
            SHELL_RC="$HOME/.bash_profile"
        fi
    fi
    
    if [ -n "$SHELL_RC" ] && [ -f "$SHELL_RC" ]; then
        if ! grep -q "$ULTRON_PATH" "$SHELL_RC"; then
            echo "" >> "$SHELL_RC"
            echo "# Ultron" >> "$SHELL_RC"
            echo "export PATH=\"$ULTRON_PATH:\$PATH\"" >> "$SHELL_RC"
            echo "  Added to $SHELL_RC"
            echo "  NOTE: Run 'source $SHELL_RC' or restart your terminal"
        else
            echo "  Already in PATH ($SHELL_RC)"
        fi
    else
        echo "  NOTE: Could not detect shell config. Add manually:"
        echo "    export PATH=\"$ULTRON_PATH:\$PATH\""
    fi
fi

echo ""
echo "======================================"
echo "  Ultron installed successfully!"
echo "======================================"
echo ""
echo "Next steps:"
echo "  1. Edit .ultron/.env with your API keys"
echo "  2. Run: ultron doctor"
echo "  3. Run: ultron run 'your task'"
echo ""
echo "Docs: https://github.com/Lucas-Grid/Ultron/blob/main/README.md"