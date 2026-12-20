#!/usr/bin/env bash
# Single-step runner for unattended Google Antigravity cloud /automation runs.
# Each cloud run starts in a fresh VM, so this script syncs state from Git,
# runs ./scripts/run_local.sh --no-prepared, and commits/pushes updated history.
set -uo pipefail

DRY_RUN=false
NO_PUSH=false
CONTENT_TYPE=""

TEMP_FILES=()

cleanup_temp_files() {
    if [[ ${#TEMP_FILES[@]} -gt 0 ]]; then
        rm -f "${TEMP_FILES[@]}" 2>/dev/null || true
    fi
}
trap cleanup_temp_files EXIT

usage() {
    cat <<'EOF'
Usage: ./scripts/run_cloud_automation.sh [options]

Options:
  --dry-run        Generate post locally without publishing or pushing state
  --type <TYPE>    Force content type: quran, hadith, dua, rabbana_dua,
                   seerah, calendar, misconception
  --no-push        Skip git commit/push of state/published_history.json
  -h, --help       Show this help message and exit

Optional Git sync environment variables (never printed):
  GH_STATE_TOKEN   Preferred fine-grained PAT (Contents: Read and write) for state sync
  GITHUB_TOKEN     Fallback token tried after ambient git auth
  GH_TOKEN         Fallback token tried after GITHUB_TOKEN

Exit codes:
  0  Completed successfully (dry-run, --no-push, or live publish with state synced)
  1  Failed before or during publish (no confirmed live post)
  2  Facebook publish SUCCEEDED, but syncing state/published_history.json failed
     (DO NOT re-run this script — the post is already live on Facebook!)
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

sanitize_output() {
    local text="${1:-}"
    if [[ -z "$text" ]]; then
        return 0
    fi
    if command -v python3 >/dev/null 2>&1; then
        _SANITIZE_INPUT="$text" python3 -c '
import os
import re

text = os.environ.get("_SANITIZE_INPUT", "")
for var in ("GH_STATE_TOKEN", "GITHUB_TOKEN", "GH_TOKEN"):
    val = os.environ.get(var, "")
    if val and len(val) >= 6:
        text = text.replace(val, "[REDACTED_TOKEN]")
text = re.sub(r"gh[pousr]_[A-Za-z0-9_]+", "[REDACTED_TOKEN]", text)
text = re.sub(r"github_pat_[A-Za-z0-9_]+", "[REDACTED_TOKEN]", text)
text = re.sub(r"(?i)\bBearer\s+\S+", "Bearer [REDACTED]", text)
text = re.sub(r"(?i)\bBasic\s+\S+", "Basic [REDACTED]", text)
text = re.sub(r"(https?://)[^@/\s]+@", r"\1[REDACTED]@", text)
print(text, end="" if text.endswith("\n") else "\n")
'
    else
        local val
        for val in "${GH_STATE_TOKEN:-}" "${GITHUB_TOKEN:-}" "${GH_TOKEN:-}"; do
            if [[ -n "$val" && ${#val} -ge 6 ]]; then
                text="${text//"$val"/[REDACTED_TOKEN]}"
            fi
        done
        printf '%s\n' "$text" | sed -E \
            -e 's/gh[pousr]_[A-Za-z0-9_]+/[REDACTED_TOKEN]/g' \
            -e 's/github_pat_[A-Za-z0-9_]+/[REDACTED_TOKEN]/g' \
            -e 's/([Bb][Ee][Aa][Rr][Ee][Rr])[[:space:]]+[^[:space:]]+/\1 [REDACTED]/g' \
            -e 's/([Bb][Aa][Ss][Ii][Cc])[[:space:]]+[^[:space:]]+/\1 [REDACTED]/g' \
            -e 's#(https?://)[^@/[:space:]]+@#\1[REDACTED]@#g'
    fi
}

parse_owner_repo() {
    local url="${1:-}"
    local path=""
    local lowered=""

    url="${url%/}"
    url="${url%.git}"
    url="${url%/}"
    lowered="$(printf '%s' "$url" | tr '[:upper:]' '[:lower:]')"

    if [[ "$lowered" =~ ^https?://([^@/]+@)?github\.com/([^/]+/[^/]+)$ ]]; then
        local prefix_len=$(( ${#url} - ${#BASH_REMATCH[2]} ))
        path="${url:prefix_len}"
    elif [[ "$lowered" =~ ^git@github\.com:([^/]+/[^/]+)$ ]]; then
        local prefix_len=$(( ${#url} - ${#BASH_REMATCH[1]} ))
        path="${url:prefix_len}"
    elif [[ "$lowered" =~ ^ssh://([^@/]+@)?github\.com(:[0-9]+)?/([^/]+/[^/]+)$ ]]; then
        local prefix_len=$(( ${#url} - ${#BASH_REMATCH[3]} ))
        path="${url:prefix_len}"
    fi

    if [[ "$path" =~ ^[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+$ ]]; then
        printf '%s\n' "$path"
    fi
}

classify_git_error() {
    local stderr_text="${1:-}"
    if printf '%s' "$stderr_text" | grep -qiE 'protected branch|GH006|repository rule violations|GH013|push declined due to repository rule|required status check'; then
        printf '%s\n' "branch_protected"
    elif printf '%s' "$stderr_text" | grep -qiE 'non-fast-forward|fetch first|Updates were rejected|tip of your current branch is behind'; then
        printf '%s\n' "non_fast_forward"
    elif printf '%s' "$stderr_text" | grep -qiE 'returned error: 403|HTTP 403|403 Forbidden|Write access to repository not granted|Permission to .* denied|denied to '; then
        printf '%s\n' "http_403_permission"
    elif printf '%s' "$stderr_text" | grep -qiE 'returned error: 401|HTTP 401|401 Unauthorized|Authentication failed|Invalid username or token|Bad credentials|could not read Username|terminal prompts disabled|Permission denied \(publickey\)'; then
        printf '%s\n' "http_401_auth"
    elif printf '%s' "$stderr_text" | grep -qiE 'Could not resolve host|Failed to connect|Connection timed out|Connection reset|Network is unreachable|Operation timed out|unable to access|SSL|TLS'; then
        printf '%s\n' "network"
    else
        printf '%s\n' "other"
    fi
}

create_askpass_script() {
    local script_path
    script_path="$(mktemp "${TMPDIR:-/tmp}/git_askpass.XXXXXX")" || return 1
    chmod 700 "$script_path" || {
        rm -f "$script_path"
        return 1
    }
    cat >"$script_path" <<'ASKPASS_EOF'
#!/usr/bin/env bash
case "${1:-}" in
    *Username*|*username*)
        printf '%s\n' "x-access-token"
        ;;
    *)
        printf '%s\n' "${_GIT_ASKPASS_TOKEN:-}"
        ;;
esac
ASKPASS_EOF
    printf '%s\n' "$script_path"
}

print_sync_failure_banner() {
    local latest_id="$1"
    local final_class="$2"
    cat >&2 <<EOF
========================================================================
PUBLISH_STATUS=succeeded
LATEST_ID=${latest_id}
STATE_SYNC_STATUS=failed (${final_class})
[CRITICAL] Post ALREADY LIVE on Facebook — DO NOT re-run ./scripts/run_cloud_automation.sh
========================================================================
EOF
}

attempt_git_push() {
    local label="$1"
    local mode="$2"
    local token="$3"
    local owner_repo="$4"
    local origin_url="$5"
    local err_file="$6"

    local is_ssh_or_userinfo=false
    local lowered_origin
    lowered_origin="$(printf '%s' "$origin_url" | tr '[:upper:]' '[:lower:]')"
    if [[ "$lowered_origin" =~ ^(git@|ssh://) || "$origin_url" == *"@"* ]]; then
        is_ssh_or_userinfo=true
    fi

    local push_args=(push origin main)
    local pull_args=(pull --rebase origin main)
    if [[ "$mode" != "ambient" && "$is_ssh_or_userinfo" == true && -n "$owner_repo" ]]; then
        local https_url="https://github.com/${owner_repo}.git"
        push_args=(push "$https_url" "HEAD:refs/heads/main")
        pull_args=(pull --rebase "$https_url" main)
    fi

    local git_config_args=()
    local askpass_script=""
    if [[ "$mode" == "token" ]]; then
        if [[ -z "$owner_repo" ]]; then
            printf '%s\n' "skipped:non_github_origin" >"$err_file"
            return 2
        fi
        git_config_args=(-c "credential.helper=" -c "http.https://github.com/.extraheader=")
        askpass_script="$(create_askpass_script)" || {
            printf '%s\n' "failed to create ephemeral GIT_ASKPASS script" >"$err_file"
            return 1
        }
        TEMP_FILES+=("$askpass_script")
    elif [[ "$mode" == "gh" ]]; then
        git_config_args=(-c "credential.helper=" -c "credential.helper=!gh auth git-credential" -c "http.https://github.com/.extraheader=")
    fi

    run_git_cmd() {
        if [[ "$mode" == "token" ]]; then
            env \
                _GIT_ASKPASS_TOKEN="$token" \
                GIT_ASKPASS="$askpass_script" \
                GIT_ASKPASS_REQUIRE="force" \
                GIT_TERMINAL_PROMPT="0" \
                git "${git_config_args[@]}" "$@"
        elif [[ "$mode" == "gh" ]]; then
            env \
                GIT_TERMINAL_PROMPT="0" \
                git "${git_config_args[@]}" "$@"
        else
            env \
                GIT_TERMINAL_PROMPT="0" \
                git "$@"
        fi
    }

    local push_rc=0
    : >"$err_file"
    if [[ ${#git_config_args[@]} -gt 0 ]]; then
        run_git_cmd "${push_args[@]}" >"$err_file" 2>&1 || push_rc=$?
    else
        env GIT_TERMINAL_PROMPT="0" git "${push_args[@]}" >"$err_file" 2>&1 || push_rc=$?
    fi

    if [[ "$push_rc" -eq 0 ]]; then
        if [[ -n "$askpass_script" ]]; then
            rm -f "$askpass_script" 2>/dev/null || true
        fi
        echo "[OK] Pushed state via ${label}."
        return 0
    fi

    local push_err
    push_err="$(cat "$err_file")"
    local err_class
    err_class="$(classify_git_error "$push_err")"

    # Never rebase on HTTP 401/403; only rebase once on non-fast-forward.
    if [[ "$err_class" == "non_fast_forward" && "$REBASED_ONCE" != true ]]; then
        REBASED_ONCE=true
        echo "[WARN] Push via ${label} rejected (non-fast-forward); retrying once after git pull --rebase." >&2
        local pull_rc=0
        if [[ ${#git_config_args[@]} -gt 0 ]]; then
            run_git_cmd "${pull_args[@]}" >>"$err_file" 2>&1 || pull_rc=$?
        else
            env GIT_TERMINAL_PROMPT="0" git "${pull_args[@]}" >>"$err_file" 2>&1 || pull_rc=$?
        fi
        if [[ "$pull_rc" -ne 0 ]]; then
            git rebase --abort >/dev/null 2>&1 || true
            if [[ -n "$askpass_script" ]]; then
                rm -f "$askpass_script" 2>/dev/null || true
            fi
            echo "[WARN] git pull --rebase failed via ${label}; rebase aborted." >&2
            return 1
        fi
        push_rc=0
        : >"$err_file"
        if [[ ${#git_config_args[@]} -gt 0 ]]; then
            run_git_cmd "${push_args[@]}" >"$err_file" 2>&1 || push_rc=$?
        else
            env GIT_TERMINAL_PROMPT="0" git "${push_args[@]}" >"$err_file" 2>&1 || push_rc=$?
        fi
        if [[ "$push_rc" -eq 0 ]]; then
            if [[ -n "$askpass_script" ]]; then
                rm -f "$askpass_script" 2>/dev/null || true
            fi
            echo "[OK] Pushed state via ${label} after rebase."
            return 0
        fi
    fi

    if [[ -n "$askpass_script" ]]; then
        rm -f "$askpass_script" 2>/dev/null || true
    fi
    return 1
}

try_contents_api_fallback() {
    local token="$1"
    local owner_repo="$2"
    local state_file="$3"
    local commit_msg="$4"
    local latest_id="$5"
    local out_file="$6"

    if ! command -v python3 >/dev/null 2>&1; then
        printf '%s\n' "other|python3 unavailable for GitHub Contents API fallback" >"$out_file"
        return 1
    fi

    _API_TOKEN="$token" \
    _API_OWNER_REPO="$owner_repo" \
    _API_STATE_FILE="$state_file" \
    _API_COMMIT_MSG="$commit_msg" \
    _API_LATEST_ID="$latest_id" \
    _API_BRANCH="main" \
    _API_BASE_URL="${GITHUB_API_URL:-https://api.github.com}" \
    python3 -c '
import base64
import json
import os
import re
import sys
import urllib.error
import urllib.parse
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

MAX_HISTORY = 1000
MAX_RECENT = 10

token = os.environ["_API_TOKEN"]
owner_repo = os.environ["_API_OWNER_REPO"]
state_file = os.environ["_API_STATE_FILE"]
commit_msg = os.environ["_API_COMMIT_MSG"]
latest_id = os.environ["_API_LATEST_ID"]
branch = os.environ.get("_API_BRANCH", "main")
base_url = os.environ.get("_API_BASE_URL", "https://api.github.com").rstrip("/")

encoded_path = urllib.parse.quote(state_file, safe="/")
encoded_branch = urllib.parse.quote(branch, safe="")
get_url = f"{base_url}/repos/{owner_repo}/contents/{encoded_path}?ref={encoded_branch}"
put_url = f"{base_url}/repos/{owner_repo}/contents/{encoded_path}"

headers = {
    "Authorization": f"Bearer {token}",
    "Accept": "application/vnd.github+json",
    "X-GitHub-Api-Version": "2022-11-28",
    "User-Agent": "automated-facebook-page-state-sync",
}

def parse_iso(ts):
    if not ts or not isinstance(ts, str):
        return None
    normalized = re.sub(r"[zZ]$", "+00:00", ts.strip())
    normalized = re.sub(r"([+-]\d{2})(\d{2})$", r"\1:\2", normalized)
    try:
        dt = datetime.fromisoformat(normalized)
        if dt.tzinfo is None:
            dt = dt.replace(tzinfo=timezone.utc)
        return dt
    except ValueError:
        return None

def union_list(first, second, limit=MAX_HISTORY):
    seen = set()
    out = []
    for item in list(first or []) + list(second or []):
        if item not in seen:
            seen.add(item)
            out.append(item)
    return out[-limit:] if len(out) > limit else out

def merge_states(remote_state, local_state):
    remote_dt = parse_iso(remote_state.get("last_published_at"))
    local_dt = parse_iso(local_state.get("last_published_at"))
    if remote_dt is not None and (local_dt is None or remote_dt > local_dt):
        merged = dict(remote_state)
    else:
        merged = dict(local_state)

    merged["published_ids"] = union_list(
        remote_state.get("published_ids"),
        local_state.get("published_ids"),
        MAX_HISTORY,
    )

    remote_by_type = remote_state.get("published_by_type") or {}
    local_by_type = local_state.get("published_by_type") or {}
    merged_by_type = {}
    for key in list(remote_by_type.keys()) + list(local_by_type.keys()):
        if key not in merged_by_type:
            merged_by_type[key] = union_list(
                remote_by_type.get(key),
                local_by_type.get(key),
                MAX_HISTORY,
            )
    merged["published_by_type"] = merged_by_type
    return merged

local_state = json.loads(Path(state_file).read_text(encoding="utf-8"))

for attempt in range(2):
    req = urllib.request.Request(get_url, headers=headers, method="GET")
    try:
        with urllib.request.urlopen(req, timeout=20) as resp:
            remote_meta = json.loads(resp.read().decode("utf-8"))
    except urllib.error.HTTPError as exc:
        body = exc.read().decode("utf-8", errors="replace")
        if exc.code == 401:
            print(f"http_401_auth|Contents API GET HTTP 401")
        elif exc.code == 403:
            if "protected branch" in body.lower() or "rule" in body.lower():
                print(f"branch_protected|Contents API GET HTTP 403 (branch rule)")
            else:
                print(f"http_403_permission|Contents API GET HTTP 403")
        elif exc.code == 404:
            print(f"other|Contents API GET HTTP 404 (token may lack repo access or file missing on branch)")
        else:
            print(f"other|Contents API GET HTTP {exc.code}")
        raise SystemExit(1)
    except urllib.error.URLError as exc:
        print(f"network|Contents API GET network error: {exc.reason}")
        raise SystemExit(1)

    sha = remote_meta.get("sha")
    content_b64 = remote_meta.get("content", "")
    remote_raw = base64.b64decode(content_b64.replace("\n", "").replace("\r", "")).decode("utf-8")
    remote_state = json.loads(remote_raw)

    remote_ids = remote_state.get("published_ids") or []
    if latest_id and latest_id != "unknown" and latest_id in remote_ids:
        print(f"synced|already present on remote ({latest_id})")
        raise SystemExit(0)

    merged_state = merge_states(remote_state, local_state)
    payload_bytes = json.dumps(merged_state, indent=2, ensure_ascii=False).encode("utf-8")
    body = json.dumps(
        {
            "message": commit_msg,
            "content": base64.b64encode(payload_bytes).decode("ascii"),
            "sha": sha,
            "branch": branch,
        }
    ).encode("utf-8")

    put_headers = dict(headers)
    put_headers["Content-Type"] = "application/json"
    put_req = urllib.request.Request(put_url, data=body, headers=put_headers, method="PUT")
    try:
        with urllib.request.urlopen(put_req, timeout=20) as resp:
            resp.read()
        print("synced|updated via GitHub Contents API")
        raise SystemExit(0)
    except urllib.error.HTTPError as exc:
        err_body = exc.read().decode("utf-8", errors="replace")
        if exc.code == 409 and attempt == 0:
            continue
        if exc.code == 401:
            print("http_401_auth|Contents API PUT HTTP 401")
        elif exc.code == 403:
            if "protected branch" in err_body.lower() or "rule" in err_body.lower():
                print("branch_protected|Contents API PUT HTTP 403 (branch rule)")
            else:
                print("http_403_permission|Contents API PUT HTTP 403")
        elif exc.code == 409:
            print("other|Contents API PUT HTTP 409 conflict after retry")
        else:
            print(f"other|Contents API PUT HTTP {exc.code}")
        raise SystemExit(1)
    except urllib.error.URLError as exc:
        print(f"network|Contents API PUT network error: {exc.reason}")
        raise SystemExit(1)
' >"$out_file" 2>&1
}

push_state_to_remote() {
    local state_file="$1"
    local commit_msg="$2"
    local latest_id="$3"

    local origin_url=""
    origin_url="$(git remote get-url origin 2>/dev/null || true)"
    local owner_repo=""
    owner_repo="$(parse_owner_repo "$origin_url")"

    local gh_state_token="${GH_STATE_TOKEN:-}"
    local github_token="${GITHUB_TOKEN:-}"
    local gh_token="${GH_TOKEN:-}"

    local gh_available=false
    local gh_auth_ok=false
    if command -v gh >/dev/null 2>&1; then
        gh_available=true
        if gh auth status >/dev/null 2>&1; then
            gh_auth_ok=true
        fi
    fi

    local github_cred_helper_set=false
    if git config --get-all credential.https://github.com.helper 2>/dev/null | grep -q '[^[:space:]]'; then
        github_cred_helper_set=true
    fi
    local http_extraheader_set=false
    if git config --get-all http.https://github.com/.extraheader 2>/dev/null | grep -q '[^[:space:]]'; then
        http_extraheader_set=true
    fi

    local err_file
    err_file="$(mktemp "${TMPDIR:-/tmp}/git_push_err.XXXXXX")" || {
        echo "[ERROR] Failed to create temporary error log for git push." >&2
        print_sync_failure_banner "$latest_id" "other"
        return 2
    }
    TEMP_FILES+=("$err_file")

    REBASED_ONCE=false
    local attempted_labels=()
    local git_attempts=0
    local all_failures_auth=true
    local last_err_class="other"
    local last_err_text=""

    run_source() {
        local label="$1"
        local mode="$2"
        local token="$3"
        local rc=0
        attempt_git_push "$label" "$mode" "$token" "$owner_repo" "$origin_url" "$err_file" || rc=$?
        if [[ "$rc" -eq 0 ]]; then
            rm -f "$err_file" 2>/dev/null || true
            return 0
        fi
        if [[ "$rc" -eq 2 ]]; then
            return 1
        fi
        git_attempts=$((git_attempts + 1))
        local raw_err
        raw_err="$(cat "$err_file" 2>/dev/null || true)"
        local err_class
        err_class="$(classify_git_error "$raw_err")"
        attempted_labels+=("${label}:${err_class}")
        last_err_class="$err_class"
        last_err_text="$raw_err"
        if [[ "$err_class" != "http_403_permission" && "$err_class" != "http_401_auth" ]]; then
            all_failures_auth=false
        fi
        echo "[WARN] Git push via ${label} failed (${err_class})." >&2
        return 1
    }

    # 1. Dedicated least-privilege override token (GH_STATE_TOKEN)
    if [[ -n "$gh_state_token" ]]; then
        if run_source "env:GH_STATE_TOKEN" "token" "$gh_state_token"; then
            return 0
        fi
    fi

    # 2. Ambient git auth (preserves Antigravity connector, existing helper, extraheader, or SSH key)
    if run_source "ambient" "ambient" ""; then
        return 0
    fi

    # 3. GITHUB_TOKEN, then GH_TOKEN (deduplicated)
    if [[ -n "$github_token" && "$github_token" != "$gh_state_token" ]]; then
        if run_source "env:GITHUB_TOKEN" "token" "$github_token"; then
            return 0
        fi
    fi
    if [[ -n "$gh_token" && "$gh_token" != "$gh_state_token" && "$gh_token" != "$github_token" ]]; then
        if run_source "env:GH_TOKEN" "token" "$gh_token"; then
            return 0
        fi
    fi

    # 4. gh CLI credential helper (per-command only; never mutates .git/config)
    if [[ "$gh_auth_ok" == true ]]; then
        if run_source "gh:git-credential" "gh" ""; then
            return 0
        fi
    fi

    # 5. GitHub Contents API fallback if all git push sources failed with 401/403
    if [[ "$git_attempts" -gt 0 && "$all_failures_auth" == true && -n "$owner_repo" ]]; then
        local api_tokens=()
        local api_labels=()
        if [[ -n "$gh_state_token" ]]; then
            api_tokens+=("$gh_state_token")
            api_labels+=("api:GH_STATE_TOKEN")
        fi
        if [[ -n "$github_token" && "$github_token" != "$gh_state_token" ]]; then
            api_tokens+=("$github_token")
            api_labels+=("api:GITHUB_TOKEN")
        fi
        if [[ -n "$gh_token" && "$gh_token" != "$gh_state_token" && "$gh_token" != "$github_token" ]]; then
            api_tokens+=("$gh_token")
            api_labels+=("api:GH_TOKEN")
        fi

        if [[ ${#api_tokens[@]} -gt 0 ]]; then
            local i=0
            while [[ "$i" -lt ${#api_tokens[@]} ]]; do
                local api_label="${api_labels[$i]}"
                local api_token="${api_tokens[$i]}"
                local api_out
                api_out="$(mktemp "${TMPDIR:-/tmp}/gh_api_out.XXXXXX")" || {
                    attempted_labels+=("${api_label}:other")
                    last_err_class="other"
                    last_err_text="failed to create temporary output file for Contents API fallback"
                    echo "[WARN] Fallback via ${api_label} failed (mktemp error)." >&2
                    i=$((i + 1))
                    continue
                }
                TEMP_FILES+=("$api_out")
                if try_contents_api_fallback "$api_token" "$owner_repo" "$state_file" "$commit_msg" "$latest_id" "$api_out"; then
                    local api_msg
                    api_msg="$(cat "$api_out" 2>/dev/null || true)"
                    rm -f "$api_out" "$err_file" 2>/dev/null || true
                    echo "[OK] Synced ${state_file} via ${api_label} (${api_msg#*|})."
                    return 0
                fi
                local api_res
                api_res="$(cat "$api_out" 2>/dev/null || true)"
                rm -f "$api_out" 2>/dev/null || true
                local api_class="${api_res%%|*}"
                local api_detail="${api_res#*|}"
                if [[ -z "$api_class" || "$api_class" == "$api_res" ]]; then
                    api_class="other"
                    api_detail="$api_res"
                fi
                attempted_labels+=("${api_label}:${api_class}")
                last_err_class="$api_class"
                last_err_text="$api_detail"
                echo "[WARN] Fallback via ${api_label} failed (${api_class})." >&2
                i=$((i + 1))
            done
        fi
    fi

    rm -f "$err_file" 2>/dev/null || true

    local gh_push_perm="n/a"
    if [[ "$gh_auth_ok" == true && -n "$owner_repo" ]]; then
        gh_push_perm="$(gh api "repos/${owner_repo}" --jq '.permissions.push' 2>/dev/null || printf '%s' "unknown")"
        gh_push_perm="$(sanitize_output "$gh_push_perm" | tr -d '\r\n')"
        if [[ -z "$gh_push_perm" ]]; then
            gh_push_perm="unknown"
        fi
    fi

    local has_gh_state_token=false
    local has_github_token=false
    local has_gh_token=false
    [[ -n "$gh_state_token" ]] && has_gh_state_token=true
    [[ -n "$github_token" ]] && has_github_token=true
    [[ -n "$gh_token" ]] && has_gh_token=true

    echo "[ERROR] Failed to sync ${state_file} to origin/main across all auth sources." >&2
    echo "[DIAG] owner_repo=${owner_repo:-unparsed}" >&2
    if [[ ${#attempted_labels[@]} -gt 0 ]]; then
        echo "[DIAG] attempted=${attempted_labels[*]}" >&2
    fi
    echo "[DIAG] GH_STATE_TOKEN=${has_gh_state_token} GITHUB_TOKEN=${has_github_token} GH_TOKEN=${has_gh_token} gh_available=${gh_available} gh_auth_ok=${gh_auth_ok} github_cred_helper_set=${github_cred_helper_set} http_extraheader_set=${http_extraheader_set} gh_push_permission=${gh_push_perm}" >&2
    if [[ -n "$last_err_text" ]]; then
        echo "[DIAG] last_error=$(sanitize_output "$last_err_text" | tr '\n' ' ' | sed -E 's/[[:space:]]+/ /g')" >&2
    fi
    echo "[HINT] Configure GH_STATE_TOKEN (fine-grained PAT with 'Contents: Read and write' on ${owner_repo:-<owner/repo>}), verify connector write permissions, or check branch rules on main." >&2
    print_sync_failure_banner "$latest_id" "$last_err_class"
    return 2
}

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
    if GIT_TERMINAL_PROMPT=0 git fetch origin main; then
        if [[ -z "$(git status --porcelain)" ]]; then
            if ! GIT_TERMINAL_PROMPT=0 git pull --ff-only origin main; then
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
                print_sync_failure_banner "$LATEST_ID" "git_stage_failed"
                exit 2
            fi
            if [[ ${#GIT_COMMIT_ARGS[@]} -gt 0 ]]; then
                if ! git "${GIT_COMMIT_ARGS[@]}" commit -m "$COMMIT_MSG"; then
                    echo "[ERROR] Failed to commit $STATE_FILE (message: $COMMIT_MSG)." >&2
                    print_sync_failure_banner "$LATEST_ID" "git_commit_failed"
                    exit 2
                fi
            else
                if ! git commit -m "$COMMIT_MSG"; then
                    echo "[ERROR] Failed to commit $STATE_FILE (message: $COMMIT_MSG)." >&2
                    print_sync_failure_banner "$LATEST_ID" "git_commit_failed"
                    exit 2
                fi
            fi

            PUSH_RC=0
            push_state_to_remote "$STATE_FILE" "$COMMIT_MSG" "$LATEST_ID" || PUSH_RC=$?
            if [[ "$PUSH_RC" -ne 0 ]]; then
                exit 2
            fi
            echo "[OK] Committed and synced $STATE_FILE (${COMMIT_MSG})."
        else
            echo "[INFO] No changes in $STATE_FILE; nothing to commit or push."
        fi
    else
        echo "[WARN] Not inside a git work tree; skipping state commit/push." >&2
    fi
fi

# 6. Exit with the runner's exit code.
exit "$EXIT_CODE"
