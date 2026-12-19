#!/usr/bin/env bash
# Runs the Facebook Quran & Hadith publisher locally with timestamped logging.
set -uo pipefail

DRY_RUN=false
PREPARE=false
LEAD_MINUTES=15
FORCE_REBUILD=false
NO_PREPARED=false
CONTENT_TYPE=""

usage() {
    cat <<'EOF'
Usage: ./scripts/run_local.sh [options]

Options:
  --dry-run                Generate post locally without publishing to Facebook
  --prepare                Pre-render the next scheduled post into staging
  --lead-minutes <N>       Minutes ahead of posting time for --prepare (default: 15)
  --force-rebuild          With --prepare, force re-rendering even if already staged
  --no-prepared            Ignore any staged prepared post and render fresh
  --type <TYPE>            Force content type: quran, hadith, dua, rabbana_dua,
                           seerah, calendar, misconception
  -h, --help               Show this help message and exit
EOF
}

while [[ $# -gt 0 ]]; do
    case "$1" in
        --dry-run)
            DRY_RUN=true
            shift
            ;;
        --prepare)
            PREPARE=true
            shift
            ;;
        --lead-minutes)
            if [[ $# -lt 2 ]]; then
                echo "[ERROR] --lead-minutes requires a value." >&2
                exit 1
            fi
            LEAD_MINUTES="$2"
            shift 2
            ;;
        --lead-minutes=*)
            LEAD_MINUTES="${1#*=}"
            shift
            ;;
        --force-rebuild)
            FORCE_REBUILD=true
            shift
            ;;
        --no-prepared)
            NO_PREPARED=true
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

if ! [[ "$LEAD_MINUTES" =~ ^[0-9]+$ ]]; then
    echo "[ERROR] Invalid --lead-minutes '$LEAD_MINUTES'. Must be a non-negative integer." >&2
    exit 1
fi

PROJECT_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$PROJECT_ROOT" || exit 1

LOG_DIR="$PROJECT_ROOT/logs"
LOG_FILE="$LOG_DIR/publish.log"
MAX_LOG_BYTES=$((5 * 1024 * 1024))

mkdir -p "$LOG_DIR"

# Rotate log file if it exceeds 5 MB
if [[ -f "$LOG_FILE" ]]; then
    LOG_SIZE=$(wc -c < "$LOG_FILE" | tr -d '[:space:]')
    if [[ "$LOG_SIZE" -gt "$MAX_LOG_BYTES" ]]; then
        mv -f "$LOG_FILE" "${LOG_FILE}.1"
    fi
fi

write_log() {
    local message="$1"
    local timestamp
    timestamp="$(date '+%Y-%m-%d %H:%M:%S')"
    local line="[$timestamp] $message"
    printf '%s\n' "$line" >> "$LOG_FILE"
    printf '%s\n' "$line"
}

PYTHON_EXE=""
if [[ -x "$PROJECT_ROOT/.venv/bin/python" ]]; then
    PYTHON_EXE="$PROJECT_ROOT/.venv/bin/python"
elif command -v python3 >/dev/null 2>&1; then
    PYTHON_EXE="$(command -v python3)"
fi

if [[ -z "$PYTHON_EXE" ]]; then
    write_log "[ERROR] Python executable not found (.venv/bin/python or python3)."
    exit 1
fi

export PYTHONIOENCODING="utf-8"

PY_ARGS=(-m src.main)
if [[ "$PREPARE" == true ]]; then
    PY_ARGS+=(--prepare --lead-minutes "$LEAD_MINUTES")
    if [[ "$FORCE_REBUILD" == true ]]; then
        PY_ARGS+=(--force-rebuild)
    fi
else
    if [[ "$DRY_RUN" == true ]]; then
        PY_ARGS+=(--dry-run)
    fi
    if [[ "$NO_PREPARED" == true ]]; then
        PY_ARGS+=(--no-prepared)
    fi
fi
if [[ -n "$CONTENT_TYPE" ]]; then
    PY_ARGS+=(--type "$CONTENT_TYPE")
fi

MODE_TAG="[PUBLISH]"
if [[ "$PREPARE" == true ]]; then
    MODE_TAG="[PREPARE]"
fi

write_log "[START]${MODE_TAG} Running: $PYTHON_EXE ${PY_ARGS[*]}"

"$PYTHON_EXE" "${PY_ARGS[@]}" 2>&1 | tee -a "$LOG_FILE"
EXIT_CODE=${PIPESTATUS[0]}

write_log "[END] Finished with exit code $EXIT_CODE"
exit "$EXIT_CODE"
