#!/usr/bin/env bash
set -euo pipefail

PLUGIN_DIR="$HOME/.gemini/config/plugins/yoke"
SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
REPO_DIR="$(cd "$SCRIPT_DIR/.." && pwd)"

ITEMS=("plugin.json" "skills" "rules" "tools")
CLI_BIN_DIR="$HOME/.local/bin"
CLI_LINK="$CLI_BIN_DIR/yoke-ctl"
CLI_TARGET="$REPO_DIR/tools/yoke_ctl.py"

echo "Yoke Agentic Workflows — Antigravity Plugin Setup"
echo "================================================="
echo ""
echo "This script creates the following symlinks inside ~/.gemini/config/plugins/yoke:"
for item in "${ITEMS[@]}"; do
    echo "  - $item → $REPO_DIR/$item"
done
echo "  - $CLI_LINK → $CLI_TARGET"
echo ""

setup_plugin_dir() {
    if [ -L "$PLUGIN_DIR" ]; then
        local current_target
        current_target="$(readlink "$PLUGIN_DIR")"
        if [ "$current_target" = "$REPO_DIR" ]; then
            echo "~/.gemini/config/plugins/yoke is currently symlinked to this repo. Converting to managed directory..."
            rm "$PLUGIN_DIR"
            mkdir -p "$PLUGIN_DIR"
            return
        fi
        echo "ERROR: ~/.gemini/config/plugins/yoke is a symlink to: $current_target"
        echo "Remove it manually and re-run this script."
        exit 1
    fi

    if [ -e "$PLUGIN_DIR" ] && [ ! -d "$PLUGIN_DIR" ]; then
        echo "ERROR: ~/.gemini/config/plugins/yoke exists but is not a directory."
        echo "Remove it manually and re-run this script."
        exit 1
    fi

    mkdir -p "$PLUGIN_DIR"
}

backup_item() {
    local item="$1"
    local backup="$PLUGIN_DIR/${item}.bak"
    if [ -e "$backup" ] || [ -L "$backup" ]; then
        local timestamp
        timestamp=$(date +%Y%m%d%H%M%S)
        backup="$PLUGIN_DIR/${item}.bak.$timestamp"
    fi
    mv "$PLUGIN_DIR/$item" "$backup"
    echo "  Backed up existing $item → $backup"
}

link_item() {
    local item="$1"
    local target="$REPO_DIR/$item"
    local link="$PLUGIN_DIR/$item"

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

read -rp "Create/update Antigravity plugin symlinks in ~/.gemini/config/plugins/yoke? [y/N]: " setup_antigravity
if [[ ! "$setup_antigravity" =~ ^[Yy]$ ]]; then
    echo ""
    echo "Skipped Antigravity setup."
    exit 0
fi

setup_plugin_dir

for item in "${ITEMS[@]}"; do
    link_item "$item"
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
echo "Done. Verify with: ls -la ~/.gemini/config/plugins/yoke ~/.local/bin/yoke-ctl"
