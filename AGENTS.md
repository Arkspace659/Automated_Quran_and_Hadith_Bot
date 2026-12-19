# Repository Instructions for AI Agents

## Commit Messages (Option B — Enforced by `.githooks/commit-msg`)

Every commit subject **must** follow versioned Conventional Commits:

```text
vMAJOR.MINOR.PATCH <type>(<optional scope>): <short imperative summary>
```

Before creating a commit:
1. Check the latest version with `git log -1 --format=%s` (e.g. `v1.0.1 ...`).
2. Bump the version according to the change type:
   - **MAJOR** (`v2.0.0`): breaking changes (`feat!:` or `BREAKING CHANGE:` footer)
   - **MINOR** (`v1.1.0`): new backward-compatible feature (`feat`)
   - **PATCH** (`v1.0.2`): `fix`, `docs`, `test`, `refactor`, `perf`, `style`, `build`, `ci`, `chore`, `revert`
3. Use an imperative, concise summary after the colon. See `CONTRIBUTING.md` for full details.

Examples:
- `v1.0.2 docs: update and enhance README`
- `v1.1.0 feat(tts): add LRU key selection with persisted cooldowns`
- `v1.1.1 fix(reels): handle missing audio stream gracefully`

## Files Never to Commit
- `.env` (secrets and API keys)
- `output/` (rendered videos/images)
- `state/tts_cache/` (cached WAV files)
- `state/tts_key_health.json` (runtime TTS key health state)
