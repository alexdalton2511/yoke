#!/usr/bin/env bash
set -euo pipefail

COPILOT_DIR="$HOME/.copilot"
SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
REPO_DIR="$(cd "$SCRIPT_DIR/.." && pwd)"

COPILOT_TARGETS=(
    "skills:$REPO_DIR/skills"
    "instructions:$REPO_DIR/instructions"
    "copilot-instructions.md:$REPO_DIR/instructions/copilot.instructions.md"
)
CLI_BIN_DIR="$HOME/.local/bin"
CLI_LINK="$CLI_BIN_DIR/yoke-ctl"
CLI_TARGET="$REPO_DIR/tools/yoke_ctl.py"

echo "Yoke Agentic Workflows — Copilot Setup"
echo "======================================="
echo ""
echo "This script creates the following symlinks inside ~/.copilot:"
for entry in "${COPILOT_TARGETS[@]}"; do
    item="${entry%%:*}"
    target="${entry#*:}"
    echo "  - $item → $target"
done
echo "  - $CLI_LINK → $CLI_TARGET"
echo ""

setup_copilot_dir() {
    if [ -L "$COPILOT_DIR" ]; then
        local current_target
        current_target="$(readlink "$COPILOT_DIR")"
        if [ "$current_target" = "$REPO_DIR" ]; then
            echo "~/.copilot is currently symlinked to this repo. Converting to managed directory..."
            rm "$COPILOT_DIR"
            mkdir -p "$COPILOT_DIR"
            return
        fi
        echo "ERROR: ~/.copilot is a symlink to: $current_target"
        echo "Remove it manually and re-run this script."
        exit 1
    fi

    if [ -e "$COPILOT_DIR" ] && [ ! -d "$COPILOT_DIR" ]; then
        echo "ERROR: ~/.copilot exists but is not a directory."
        echo "Remove it manually and re-run this script."
        exit 1
    fi

    mkdir -p "$COPILOT_DIR"
}

backup_item() {
    local item="$1"
    local backup="$COPILOT_DIR/${item}.bak"
    if [ -e "$backup" ] || [ -L "$backup" ]; then
        local timestamp
        timestamp=$(date +%Y%m%d%H%M%S)
        backup="$COPILOT_DIR/${item}.bak.$timestamp"
    fi
    mv "$COPILOT_DIR/$item" "$backup"
    echo "  Backed up existing $item → $backup"
}

link_item() {
    local item="$1"
    local target="$2"
    local link="$COPILOT_DIR/$item"

    if [ -L "$link" ]; then
        local current_target
        current_target="$(readlink "$link")"
        if [ "$current_target" = "$target" ]; then
            echo "  ✓ $item already symlinked correctly"
            return
        fi
        echo "  $item is symlinked elsewhere; replacing..."
        rm "$link"
    elif [ -e "$link" ]; then
        backup_item "$item"
    fi

    ln -s "$target" "$link"
    echo "  ✓ Symlinked $item → $target"
}

read -rp "Create/update Copilot symlinks in ~/.copilot? [y/N]: " setup_copilot
if [[ ! "$setup_copilot" =~ ^[Yy]$ ]]; then
    echo ""
    echo "Skipped Copilot setup."
    exit 0
fi

setup_copilot_dir

for entry in "${COPILOT_TARGETS[@]}"; do
    item="${entry%%:*}"
    target="${entry#*:}"
    link_item "$item" "$target"
done

chmod +x "$CLI_TARGET"
mkdir -p "$CLI_BIN_DIR"
if [ -L "$CLI_LINK" ] && [ "$(readlink "$CLI_LINK")" = "$CLI_TARGET" ]; then
    echo "  ✓ $CLI_LINK already symlinked correctly"
else
    ln -sfn "$CLI_TARGET" "$CLI_LINK"
    echo "  ✓ Symlinked $CLI_LINK → $CLI_TARGET"
fi

echo ""
echo "Done. Verify with: ls -la ~/.copilot ~/.local/bin/yoke-ctl"
