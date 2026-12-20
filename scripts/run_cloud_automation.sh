#!/usr/bin/env bash
# Single-step runner for unattended Google Antigravity cloud /automation runs.
# Each cloud run starts in a fresh VM, so this script syncs state from Git,
# runs ./scripts/run_local.sh --no-prepared, and commits/pushes updated history.
set -uo pipefail

DRY_RUN=false
NO_PUSH=false
CONTENT_TYPE=""

usage() {
    cat <<'EOF'
Usage: ./scripts/run_cloud_automation.sh [options]

Options:
  --dry-run        Generate post locally without publishing or pushing state
  --type <TYPE>    Force content type: quran, hadith, dua, rabbana_dua,
                   seerah, calendar, misconception
  --no-push        Skip git commit/push of state/published_history.json
  -h, --help       Show this help message and exit
EOF
}

while [[ $# -gt 0 ]]; do
    case "$1" in
        --dry-run)
            DRY_RUN=true
            shift
            ;;
        --no-push)
            NO_PUSH=true
            shift
            ;;
        --type)
            if [[ $# -lt 2 ]]; then
                echo "[ERROR] --type requires a value." >&2
                exit 1
            fi
            CONTENT_TYPE="$2"
            shift 2
            ;;
        --type=*)
            CONTENT_TYPE="${1#*=}"
            shift
            ;;
        -h|--help)
            usage
            exit 0
            ;;
        *)
            echo "[ERROR] Unknown option: $1" >&2
            usage >&2
            exit 1
            ;;
    esac
done

if [[ -n "$CONTENT_TYPE" ]]; then
    case "$CONTENT_TYPE" in
        quran|hadith|dua|rabbana_dua|seerah|calendar|misconception)
            ;;
        *)
            echo "[ERROR] Invalid --type '$CONTENT_TYPE'. Allowed: quran, hadith, dua, rabbana_dua, seerah, calendar, misconception" >&2
            exit 1
            ;;
    esac
fi

# 1. Resolve repository root from script location and enter it.
PROJECT_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$PROJECT_ROOT" || exit 1

# 2. Verify required Facebook credentials for live runs (never print values).
if [[ "$DRY_RUN" != true ]]; then
    MISSING_VARS=()
    if [[ -z "${FB_PAGE_ID:-}" ]]; then
        MISSING_VARS+=("FB_PAGE_ID")
    fi
    if [[ -z "${FB_ACCESS_TOKEN:-}" ]]; then
        MISSING_VARS+=("FB_ACCESS_TOKEN")
    fi
    if [[ ${#MISSING_VARS[@]} -gt 0 ]]; then
        echo "[ERROR] Missing required environment variable(s): ${MISSING_VARS[*]}" >&2
        exit 1
    fi
fi

# 3. Safely sync latest remote state before generating/publishing.
if git rev-parse --is-inside-work-tree >/dev/null 2>&1; then
    if git fetch origin main; then
        if [[ -z "$(git status --porcelain)" ]]; then
            if ! git pull --ff-only origin main; then
                echo "[WARN] Could not fast-forward from origin/main; continuing with current HEAD." >&2
            fi
        else
            echo "[WARN] Working tree is not clean; skipping git pull --ff-only origin main." >&2
        fi
    else
        echo "[WARN] git fetch origin main failed (offline or unreachable); continuing with current HEAD." >&2
    fi
else
    echo "[WARN] Not inside a git work tree; skipping state sync." >&2
fi

# 4. Run the local publisher in single-step mode (ignore any staged prepared post).
RUNNER_ARGS=(--no-prepared)
if [[ "$DRY_RUN" == true ]]; then
    RUNNER_ARGS+=(--dry-run)
fi
if [[ -n "$CONTENT_TYPE" ]]; then
    RUNNER_ARGS+=(--type "$CONTENT_TYPE")
fi

EXIT_CODE=0
./scripts/run_local.sh "${RUNNER_ARGS[@]}" || EXIT_CODE=$?

# 5. Persist updated publication history on successful live runs.
STATE_FILE="state/published_history.json"
if [[ "$EXIT_CODE" -eq 0 && "$DRY_RUN" != true && "$NO_PUSH" != true ]]; then
    if git rev-parse --is-inside-work-tree >/dev/null 2>&1; then
        if ! git diff --quiet -- "$STATE_FILE"; then
            LATEST_ID="$(python3 -c '
import json
from pathlib import Path

try:
    data = json.loads(Path("state/published_history.json").read_text(encoding="utf-8"))
    ids = data.get("published_ids") or []
    print(ids[-1] if ids else "unknown")
except Exception:
    print("unknown")
')"
            NEXT_VERSION="$(python3 -c '
import re
import subprocess

try:
    out = subprocess.check_output(
        ["git", "log", "-n", "50", "--format=%s"],
        text=True,
        stderr=subprocess.DEVNULL,
    )
    for line in out.splitlines():
        m = re.match(r"^v(\d+)\.(\d+)\.(\d+)\s", line)
        if m:
            print(f"v{m.group(1)}.{m.group(2)}.{int(m.group(3)) + 1}")
            raise SystemExit(0)
except Exception:
    pass
print("v1.0.0")
')"
            COMMIT_MSG="${NEXT_VERSION} chore(state): record automated post ${LATEST_ID}"

            GIT_COMMIT_ARGS=()
            if ! git config user.name >/dev/null 2>&1; then
                GIT_COMMIT_ARGS+=(-c "user.name=Antigravity Automation")
            fi
            if ! git config user.email >/dev/null 2>&1; then
                GIT_COMMIT_ARGS+=(-c "user.email=automation@antigravity.local")
            fi

            if ! git add -- "$STATE_FILE"; then
                echo "[ERROR] Failed to stage $STATE_FILE." >&2
                exit 1
            fi
            if ! git "${GIT_COMMIT_ARGS[@]}" commit -m "$COMMIT_MSG"; then
                echo "[ERROR] Failed to commit $STATE_FILE (message: $COMMIT_MSG)." >&2
                exit 1
            fi
            if command -v gh >/dev/null 2>&1 && gh auth status >/dev/null 2>&1; then
                if ! git config --get-all credential.https://github.com.helper 2>/dev/null | grep -q '[^[:space:]]'; then
                    gh auth setup-git >/dev/null 2>&1 || true
                fi
            fi
            if ! git push origin main; then
                echo "[WARN] First git push failed; retrying once after git pull --rebase origin main." >&2
                if ! git pull --rebase origin main; then
                    git rebase --abort >/dev/null 2>&1 || true
                    echo "[ERROR] git pull --rebase origin main failed; aborting push of $STATE_FILE." >&2
                    echo "[HINT] Check git credentials (e.g. 'gh auth setup-git'), repo write permissions, or conflicts in $STATE_FILE." >&2
                    exit 1
                fi
                if ! git push origin main; then
                    echo "[ERROR] Failed to push updated $STATE_FILE to origin/main after rebase." >&2
                    echo "[HINT] Check git credentials (e.g. 'gh auth setup-git'), repo write permissions, or branch protection on main." >&2
                    exit 1
                fi
            fi
            echo "[OK] Committed and pushed $STATE_FILE (${COMMIT_MSG})."
        else
            echo "[INFO] No changes in $STATE_FILE; nothing to commit or push."
        fi
    else
        echo "[WARN] Not inside a git work tree; skipping state commit/push." >&2
    fi
fi

# 6. Exit with the runner's exit code.
exit "$EXIT_CODE"
