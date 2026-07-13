#!/usr/bin/env bash
set -e # Exit immediately if any command fails

# Capture the core configuration arguments
WORKSPACE_FOLDER="$1"
FILE_NAME="$2"
PREFIX="$3"

# Shift the positional arguments by 3. 
# Now, "$@" represents ONLY the list of files/dirs to copy.
shift 3

TARGET_DIR="${WORKSPACE_FOLDER}/.worktrees/${FILE_NAME}"
BRANCH_NAME="${PREFIX}${FILE_NAME}"

echo "🚀 Starting worktree creation for branch: ${BRANCH_NAME}"

# 1. Create Git worktree
git worktree add "${TARGET_DIR}" -b "${BRANCH_NAME}"

# 2. Copy workspace file if it exists
if [ -f "${WORKSPACE_FOLDER}/main.code-workspace" ]; then
    echo "📋 Copying main.code-workspace..."
    cp "${WORKSPACE_FOLDER}/main.code-workspace" "${TARGET_DIR}/${FILE_NAME}.code-workspace"
else
    echo "⚠️ main.code-workspace not found, skipping copy."
fi

# 3. Dynamic Sync Loop (Handles any number of files or directories)
for ITEM in "$@"; do
    SRC_PATH="${WORKSPACE_FOLDER}/${ITEM}"
    DEST_PATH="${TARGET_DIR}/${ITEM}"

    if [ -e "$SRC_PATH" ]; then
        echo "📂 Syncing: ${ITEM}"
        # Ensure the parent directory structure exists in the target worktree
        mkdir -p "$(dirname "$DEST_PATH")"
        # Copy recursively (works for both files and directories)
        cp -r "$SRC_PATH" "$DEST_PATH"
    else
        echo "⚠️ Warning: '${ITEM}' not found in workspace root, skipping."
    fi
done

# 4. Open the new workspace
echo "✨ Opening fresh VS Code instance..."
code "${TARGET_DIR}/${FILE_NAME}.code-workspace"