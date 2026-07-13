#!/usr/bin/env bash
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
REPO_DIR="$(cd "$SCRIPT_DIR/.." && pwd)"

# ---------------------------------------------------------------------------
# VS Code: User settings / tasks / scripts
# ---------------------------------------------------------------------------

echo ""
echo "VS Code User Config — Symlink Setup"
echo "===================================="
echo ""

read -rp "Create VS Code User config symlinks? [y/N]: " setup_vscode
if [[ "$setup_vscode" =~ ^[Yy]$ ]]; then
    case "$(uname -s)" in
        Linux*)  VSCODE_USER_DIR="$HOME/.config/Code/User" ;;
        Darwin*) VSCODE_USER_DIR="$HOME/Library/Application Support/Code/User" ;;
        *)
            echo "Unsupported OS: $(uname -s). Skipping VS Code config symlinks."
            VSCODE_USER_DIR=""
            ;;
    esac

    if [ -n "$VSCODE_USER_DIR" ]; then
        mkdir -p "$VSCODE_USER_DIR/scripts"

        symlink_vscode_file() {
            local src="$1"
            local dest="$2"
            local name
            name="$(basename "$dest")"
            local timestamp

            if [ -L "$dest" ]; then
                local current_target
                current_target="$(readlink "$dest")"
                if [ "$current_target" = "$src" ]; then
                    echo "✓ $name already points to this repo. Nothing to do."
                    return
                fi
                echo "Replacing existing symlink: $name"
                rm "$dest"
            elif [ -e "$dest" ]; then
                local backup="$dest.bak"
                if [ -e "$backup" ]; then
                    timestamp=$(date +%Y%m%d%H%M%S)
                    backup="$dest.bak.$timestamp"
                fi
                mv "$dest" "$backup"
                echo "Backed up existing $name → $backup"
            fi

            ln -s "$src" "$dest"
            echo "✓ Symlinked $name"
        }

        symlink_vscode_file "$REPO_DIR/.vscode/scripts/create_worktree.sh" "$VSCODE_USER_DIR/scripts/create_worktree.sh"
        symlink_vscode_file "$REPO_DIR/.vscode/scripts/remove_worktree.sh" "$VSCODE_USER_DIR/scripts/remove_worktree.sh"
        symlink_vscode_file "$REPO_DIR/.vscode/tasks.json" "$VSCODE_USER_DIR/tasks.json"

        echo ""
        echo "Verify with: ls -la \"$VSCODE_USER_DIR\" && ls -la \"$VSCODE_USER_DIR/scripts\""
    fi
else
    echo ""
    echo "Skipped VS Code config symlinks."
fi
