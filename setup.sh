#!/usr/bin/env bash
# setup.sh — One-command installer for reels-workflow
# Works on Linux, macOS, and WSL2
set -euo pipefail

REPO_DIR="$(cd "$(dirname "$0")" && pwd)"
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m'

log()  { echo -e "${GREEN}[✓]${NC} $1"; }
warn() { echo -e "${YELLOW}[!]${NC} $1"; }
err()  { echo -e "${RED}[✗]${NC} $1"; exit 1; }

echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo "  YouTube Reels Workflow — Setup"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo ""

# ── Check OS ──
OS="$(uname -s)"
case "$OS" in
    Linux*)  PLATFORM="linux";;
    Darwin*) PLATFORM="macos";;
    MINGW*|MSYS*|CYGWIN*) PLATFORM="windows";;
    *) err "Unsupported OS: $OS";;
esac
log "Detected platform: $PLATFORM"

# ── Install system deps ──
install_system_deps() {
    if command -v apt-get &>/dev/null; then
        sudo apt-get update -qq
        sudo apt-get install -y -qq ffmpeg python3 python3-pip python3-venv curl jq
    elif command -v brew &>/dev/null; then
        brew install ffmpeg python3 curl jq
    elif command -v pacman &>/dev/null; then
        sudo pacman -S --noconfirm ffmpeg python python-pip curl jq
    else
        warn "Unknown package manager — ensure ffmpeg, python3, curl, jq are installed"
    fi
}

echo ""
echo "Step 1/5: System dependencies"
install_system_deps
log "System deps installed"

# ── Install yt-dlp ──
echo ""
echo "Step 2/5: yt-dlp"
if command -v yt-dlp &>/dev/null; then
    log "yt-dlp already installed: $(yt-dlp --version)"
else
    pip3 install --user yt-dlp 2>/dev/null || pip install --user yt-dlp
    log "yt-dlp installed"
fi

# ── Install Node.js deps ──
echo ""
echo "Step 3/5: Node.js dependencies"
if [ -f "$REPO_DIR/package.json" ]; then
    cd "$REPO_DIR"
    npm install --silent 2>/dev/null
    log "Node.js deps installed"
else
    warn "No package.json found — skipping Node.js deps"
fi

# ── Python venv ──
echo ""
echo "Step 4/5: Python virtual environment"
if [ ! -d "$REPO_DIR/.venv" ]; then
    python3 -m venv "$REPO_DIR/.venv"
    log "Created .venv"
fi
source "$REPO_DIR/.venv/bin/activate"
pip install --quiet --upgrade pip
if [ -f "$REPO_DIR/requirements.txt" ]; then
    pip install --quiet -r "$REPO_DIR/requirements.txt"
fi
log "Python venv ready"

# ── Config ──
echo ""
echo "Step 5/5: Configuration"
if [ ! -f "$REPO_DIR/config/config.yaml" ]; then
    cp "$REPO_DIR/config/config.example.yaml" "$REPO_DIR/config/config.yaml"
    log "Created config/config.yaml from template"
    warn "EDIT config/config.yaml with your API keys before running!"
else
    log "config/config.yaml already exists"
fi

# ── Make scripts executable ──
chmod +x "$REPO_DIR/scripts/"*.sh 2>/dev/null || true
chmod +x "$REPO_DIR/setup.sh" 2>/dev/null || true

echo ""
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo -e "${GREEN}Setup complete!${NC}"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo ""
echo "Next steps:"
echo "  1. Edit config/config.yaml with your API keys"
echo "  2. Read WORKFLOW.md for full instructions"
echo "  3. Test: ./scripts/download.sh <youtube-url>"
echo ""
