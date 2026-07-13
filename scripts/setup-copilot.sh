#!/usr/bin/env bash
set -euo pipefail

COPILOT_DIR="$HOME/.copilot"
SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
REPO_DIR="$(cd "$SCRIPT_DIR/.." && pwd)"

echo "Yoke Agentic Workflows — Copilot Setup"
echo "======================================="
echo ""
echo "This script symlinks ~/.copilot → $REPO_DIR"
echo ""

if [ -L "$COPILOT_DIR" ]; then
    CURRENT_TARGET="$(readlink "$COPILOT_DIR")"
    if [ "$CURRENT_TARGET" = "$REPO_DIR" ]; then
        echo "✓ ~/.copilot already points to this repo. Nothing to do."
        exit 0
    fi
    echo "~/.copilot is a symlink pointing to: $CURRENT_TARGET"
    echo ""
fi

if [ -e "$COPILOT_DIR" ] || [ -L "$COPILOT_DIR" ]; then
    echo "~/.copilot already exists."
    echo ""
    echo "Choose an option:"
    echo "  1) Backup and replace — move ~/.copilot to ~/.copilot.bak and create symlink"
    echo "  2) Migrate content — migrate existing content from ~/.copilot into this repo, then create symlink"
    echo "  3) Exit — abort with no changes"
    echo ""
    read -rp "Enter choice [1/2/3]: " choice

    case "$choice" in
        1)
            BACKUP_DIR="$HOME/.copilot.bak"
            if [ -e "$BACKUP_DIR" ]; then
                TIMESTAMP=$(date +%Y%m%d%H%M%S)
                BACKUP_DIR="$HOME/.copilot.bak.$TIMESTAMP"
            fi
            echo ""
            echo "Moving ~/.copilot → $BACKUP_DIR"
            mv "$COPILOT_DIR" "$BACKUP_DIR"
            echo "Backup created at: $BACKUP_DIR"
            ;;
        2)
            echo ""
            echo "Migrating content from ~/.copilot into this repo..."
            echo ""

            MIGRATED=0

            # Migrate skills
            if [ -d "$COPILOT_DIR/skills" ]; then
                for skill_dir in "$COPILOT_DIR/skills"/*/; do
                    [ -d "$skill_dir" ] || continue
                    skill_name="$(basename "$skill_dir")"
                    dest="$REPO_DIR/skills/$skill_name"
                    if [ -d "$dest" ]; then
                        echo "  SKIP (already exists): skills/$skill_name"
                    else
                        cp -r "$skill_dir" "$dest"
                        echo "  COPIED: skills/$skill_name"
                        MIGRATED=$((MIGRATED + 1))
                    fi
                done
            fi

            # Migrate agents
            if [ -d "$COPILOT_DIR/agents" ]; then
                mkdir -p "$REPO_DIR/agents"
                for agent_file in "$COPILOT_DIR/agents"/*; do
                    [ -f "$agent_file" ] || continue
                    agent_name="$(basename "$agent_file")"
                    dest="$REPO_DIR/agents/$agent_name"
                    if [ -f "$dest" ]; then
                        echo "  SKIP (already exists): agents/$agent_name"
                    else
                        cp "$agent_file" "$dest"
                        echo "  COPIED: agents/$agent_name"
                        MIGRATED=$((MIGRATED + 1))
                    fi
                done
            fi

            # Migrate ide directory
            if [ -d "$COPILOT_DIR/ide" ]; then
                if [ -d "$REPO_DIR/ide" ]; then
                    echo "  SKIP (already exists): ide/"
                else
                    cp -r "$COPILOT_DIR/ide" "$REPO_DIR/ide"
                    echo "  COPIED: ide/"
                    MIGRATED=$((MIGRATED + 1))
                fi
            fi

            echo ""
            if [ $MIGRATED -gt 0 ]; then
                echo "Migrated $MIGRATED item(s). Review with: git status"
                echo "Commit on a branch and open a PR to share with the team."
            else
                echo "Nothing new to migrate."
            fi

            echo ""
            echo "Now replacing ~/.copilot with symlink..."
            BACKUP_DIR="$HOME/.copilot.bak"
            if [ -e "$BACKUP_DIR" ]; then
                TIMESTAMP=$(date +%Y%m%d%H%M%S)
                BACKUP_DIR="$HOME/.copilot.bak.$TIMESTAMP"
            fi
            mv "$COPILOT_DIR" "$BACKUP_DIR"
            echo "Original backed up to: $BACKUP_DIR"
            ;;
        3|*)
            echo "Exiting without changes."
            exit 0
            ;;
    esac
fi

read -rp "Create Copilot symlink ~/.copilot → $REPO_DIR? [y/N]: " setup_copilot
if [[ "$setup_copilot" =~ ^[Yy]$ ]]; then
    ln -s "$REPO_DIR" "$COPILOT_DIR"
    echo ""
    echo "✓ Symlink created: ~/.copilot → $REPO_DIR"
    echo ""
    echo "Verify with: ls -la ~/.copilot"
else
    echo ""
    echo "Skipped Copilot symlink."
fi
