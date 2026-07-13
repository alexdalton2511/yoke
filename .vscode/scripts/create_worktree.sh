#!/usr/bin/env bash
set -e # Exit immediately if any command fails

# Colors
RESET=$'\033[0m'
BOLD=$'\033[1m'
DIM=$'\033[2m'
RED=$'\033[31m'
GREEN=$'\033[32m'
YELLOW=$'\033[33m'
CYAN=$'\033[36m'

# Capture base configuration arguments
CURRENT_WORKSPACE="$1"
FILE_NAME="$2"

# Shift by 2 so "$@" targets copy items exclusively
shift 2

# 1. Dynamically discover sibling repositories in the parent folder
PARENT_DIR="$(dirname "$CURRENT_WORKSPACE")"

REPO_PATHS=()
while IFS= read -r line; do
    [ -n "$line" ] && REPO_PATHS+=("$line")
done < <(find "$PARENT_DIR" -maxdepth 2 -type d -name ".git" | sed 's/\/\.git$//' | sort)

if [ ${#REPO_PATHS[@]} -eq 0 ]; then
    echo "${RED}${BOLD}❌ Error:${RESET}${RED} No Git repositories found in $PARENT_DIR${RESET}"
    exit 1
fi

echo "${BOLD}${CYAN}📦 Discovered Repositories in Workspace Context:${RESET}"
for i in "${!REPO_PATHS[@]}"; do
    echo "  ${YELLOW}$((i+1)))${RESET} $(basename "${REPO_PATHS[$i]}")"
done
echo "${DIM}------------------------------------------------${RESET}"

# Prompt the user to choose an environment out of the list
while true; do
    read -r -p "${CYAN}Select target repository (1-${#REPO_PATHS[@]}):${RESET} " CHOICE
    if [[ "$CHOICE" =~ ^[0-9]+$ ]] && [ "$CHOICE" -ge 1 ] && [ "$CHOICE" -le "${#REPO_PATHS[@]}" ]; then
        TARGET_REPO="${REPO_PATHS[$((CHOICE-1))]}"
        break
    else
        echo "${RED}❌ Invalid choice. Please pick a number from the menu.${RESET}"
    fi
done

# Prompt for branch prefix
PREFIX_OPTIONS=("feature/" "refactor/" "fix/" "release/" "chore/" "docs/" "(none)")
echo ""
echo "${BOLD}${CYAN}🏷️  Select branch prefix:${RESET}"
for i in "${!PREFIX_OPTIONS[@]}"; do
    echo "  ${YELLOW}$((i+1)))${RESET} ${PREFIX_OPTIONS[$i]}"
done
while true; do
    read -r -p "${CYAN}Select prefix (1-${#PREFIX_OPTIONS[@]}):${RESET} " PCHOICE
    if [[ "$PCHOICE" =~ ^[0-9]+$ ]] && [ "$PCHOICE" -ge 1 ] && [ "$PCHOICE" -le "${#PREFIX_OPTIONS[@]}" ]; then
        PREFIX="${PREFIX_OPTIONS[$((PCHOICE-1))]}"
        [ "$PREFIX" = "(none)" ] && PREFIX=""
        break
    else
        echo "${RED}❌ Invalid choice. Please pick a number from the menu.${RESET}"
    fi
done

# Prompt for source branch
read -r -p "${CYAN}Source branch or commit SHA [main]:${RESET} " SOURCE_BRANCH
SOURCE_BRANCH="${SOURCE_BRANCH:-main}"

TARGET_DIR="${TARGET_REPO}/.worktrees/${FILE_NAME}"
BRANCH_NAME="${PREFIX}${FILE_NAME}"

echo ""
echo "${GREEN}${BOLD}🌿 Preparing branch '${BRANCH_NAME}' from '${SOURCE_BRANCH}' in $(basename "$TARGET_REPO")...${RESET}"
echo "${DIM}------------------------------------------------${RESET}"

# 2. Execute Git operations against the chosen target repository
git -C "${TARGET_REPO}" worktree add "${TARGET_DIR}" -b "${BRANCH_NAME}" "${SOURCE_BRANCH}"

# 3. Copy workspace configuration if available
HAS_WORKSPACE=false
if [ -f "${TARGET_REPO}/main.code-workspace" ]; then
    echo "  ${GREEN}📋 Copying main.code-workspace...${RESET}"
    cp "${TARGET_REPO}/main.code-workspace" "${TARGET_DIR}/${FILE_NAME}.code-workspace"
    HAS_WORKSPACE=true
fi

# 4. Dynamic Sync Loop for git-ignored files
for ITEM in "$@"; do
    SRC_PATH="${TARGET_REPO}/${ITEM}"
    DEST_PATH="${TARGET_DIR}/${ITEM}"

    if [ -e "$SRC_PATH" ]; then
        echo "  ${GREEN}📂 Syncing: ${ITEM}${RESET}"
        mkdir -p "$(dirname "$DEST_PATH")"
        cp -r "$SRC_PATH" "$DEST_PATH"
    fi
done

# 5. Open the newly prepared environment
echo ""
echo "${BOLD}${GREEN}✨ Launching environment window...${RESET}"
if [ "$HAS_WORKSPACE" = true ]; then
    code -n "${TARGET_DIR}/${FILE_NAME}.code-workspace"
else
    code -n "${TARGET_DIR}"
fi