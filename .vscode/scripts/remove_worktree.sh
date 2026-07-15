#!/usr/bin/env bash
set -e # Exit immediately if a command fails

# Colors
RESET=$'\033[0m'
BOLD=$'\033[1m'
DIM=$'\033[2m'
RED=$'\033[31m'
GREEN=$'\033[32m'
YELLOW=$'\033[33m'
CYAN=$'\033[36m'

CURRENT_WORKSPACE="${1:-$PWD}"
PARENT_DIR="$(dirname "$CURRENT_WORKSPACE")"

# 1. Discover sibling Git repositories
REPO_PATHS=()
while IFS= read -r line; do
    [ -n "$line" ] && REPO_PATHS+=("$line")
done < <(find "$PARENT_DIR" -maxdepth 2 -type d -name ".git" | sed 's|/\.git$||' | sort)

if [ ${#REPO_PATHS[@]} -eq 0 ]; then
    echo "${RED}${BOLD}❌ Error:${RESET}${RED} No Git repositories found in $PARENT_DIR${RESET}"
    exit 1
fi

echo "${BOLD}${CYAN}📦 Discovered Repositories in Workspace Context:${RESET}"
for i in "${!REPO_PATHS[@]}"; do
    echo "  ${YELLOW}$((i+1)))${RESET} $(basename "${REPO_PATHS[$i]}")"
done
echo "${DIM}------------------------------------------------${RESET}"

while true; do
    read -r -p "${CYAN}Select target repository (1-${#REPO_PATHS[@]}):${RESET} " CHOICE
    if [[ "$CHOICE" =~ ^[0-9]+$ ]] && [ "$CHOICE" -ge 1 ] && [ "$CHOICE" -le "${#REPO_PATHS[@]}" ]; then
        TARGET_REPO="${REPO_PATHS[$((CHOICE-1))]}"
        break
    else
        echo "${RED}❌ Invalid choice. Please pick a number from the menu.${RESET}"
    fi
done

# 2. List worktrees for the selected repository
WORKTREE_PATHS=()
WORKTREE_BRANCHES=()

parse_worktrees() {
    local path="" branch="" line
    while IFS= read -r line; do
        if [[ "$line" == worktree\ * ]]; then
            path="${line#worktree }"
        elif [[ "$line" == branch\ * ]]; then
            branch="${line#branch }"
            branch="${branch#refs/heads/}"
        elif [[ -z "$line" && -n "$path" ]]; then
            if [ "$path" != "$TARGET_REPO" ]; then
                WORKTREE_PATHS+=("$path")
                WORKTREE_BRANCHES+=("$branch")
            fi
            path=""
            branch=""
        fi
    done < <(git -C "$TARGET_REPO" worktree list --porcelain)

    if [ -n "$path" ] && [ "$path" != "$TARGET_REPO" ]; then
        WORKTREE_PATHS+=("$path")
        WORKTREE_BRANCHES+=("$branch")
    fi
}

parse_worktrees

if [ ${#WORKTREE_PATHS[@]} -eq 0 ]; then
    echo "${YELLOW}⚠️  No removable worktrees found in $(basename "$TARGET_REPO").${RESET}"
    exit 0
fi

echo ""
echo "${BOLD}${CYAN}🌿 Worktrees in $(basename "$TARGET_REPO"):${RESET}"
for i in "${!WORKTREE_PATHS[@]}"; do
    branch_display="${WORKTREE_BRANCHES[$i]:-(detached)}"
    echo "  ${YELLOW}$((i+1)))${RESET} ${branch_display}"
    echo "     ${DIM}${WORKTREE_PATHS[$i]}${RESET}"
done
echo "${DIM}------------------------------------------------${RESET}"

while true; do
    read -r -p "${CYAN}Select worktree to remove (1-${#WORKTREE_PATHS[@]}):${RESET} " CHOICE
    if [[ "$CHOICE" =~ ^[0-9]+$ ]] && [ "$CHOICE" -ge 1 ] && [ "$CHOICE" -le "${#WORKTREE_PATHS[@]}" ]; then
        TARGET_PATH="${WORKTREE_PATHS[$((CHOICE-1))]}"
        TARGET_BRANCH="${WORKTREE_BRANCHES[$((CHOICE-1))]}"
        break
    else
        echo "${RED}❌ Invalid choice. Please pick a number from the menu.${RESET}"
    fi
done

# 3. Prompt for branch deletion
echo ""
if [ -n "$TARGET_BRANCH" ]; then
    read -r -p "${CYAN}Delete associated branch '${TARGET_BRANCH}'? [y/N]:${RESET} " DELETE_BRANCH
else
    echo "${YELLOW}⚠️  Worktree is detached; no branch to delete.${RESET}"
    DELETE_BRANCH="n"
fi

echo ""
echo "${GREEN}${BOLD}🗑️  Removing worktree at:${RESET}"
echo "   ${DIM}${TARGET_PATH}${RESET}"
echo "${DIM}------------------------------------------------${RESET}"

FORCE_FLAG=""
if ! git -C "$TARGET_REPO" worktree remove "$TARGET_PATH" 2>/tmp/worktree_remove.err; then
    ERROR_MSG="$(cat /tmp/worktree_remove.err)"
    if [[ "$ERROR_MSG" == *"use --force to delete it"* ]]; then
        echo "${YELLOW}⚠️  Worktree contains modified or untracked files.${RESET}"
        echo ""
        echo "${BOLD}${CYAN}📝 Modified files:${RESET}"
        git -C "$TARGET_PATH" --no-pager diff --name-only
        echo ""
        echo "${BOLD}${CYAN}🗂️  Untracked files:${RESET}"
        git -C "$TARGET_PATH" --no-pager ls-files --others --exclude-standard
        echo ""
        read -r -p "${CYAN}Force remove and discard these files? [y/N]:${RESET} " FORCE_DELETE
        if [[ "$FORCE_DELETE" =~ ^[Yy]$ ]]; then
            FORCE_FLAG="--force"
        else
            echo "${YELLOW}❌ Cancelled.${RESET}"
            exit 0
        fi
    else
        echo "${RED}${BOLD}❌ Error:${RESET}${RED} $ERROR_MSG${RESET}"
        exit 1
    fi
fi

if [ -n "$FORCE_FLAG" ]; then
    git -C "$TARGET_REPO" worktree remove "$FORCE_FLAG" "$TARGET_PATH"
fi

if [[ "$DELETE_BRANCH" =~ ^[Yy]$ ]]; then
    echo "  ${GREEN}🌿 Deleting branch '${TARGET_BRANCH}'...${RESET}"
    git -C "$TARGET_REPO" branch -D "$TARGET_BRANCH" || echo "${YELLOW}⚠️  Could not delete branch; it may be checked out elsewhere.${RESET}"
fi

echo ""
echo "${BOLD}${GREEN}✅ Done.${RESET}"
