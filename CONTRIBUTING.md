# Contributing & Versioning Guide

This repository follows **Option B**: every commit message starts with a **Semantic Versioning (`vMAJOR.MINOR.PATCH`)** prefix followed by a **Conventional Commit** summary.

## 1. Commit Message Format

```text
vMAJOR.MINOR.PATCH <type>(<optional scope>): <short imperative summary>
```

Allowed types:
- `feat`: new feature (bumps **MINOR**, e.g. `v1.0.0` → `v1.1.0`)
- `fix`: bug fix (bumps **PATCH**, e.g. `v1.0.0` → `v1.0.1`)
- `docs`: documentation only (bump **PATCH**)
- `test`: adding or updating tests (bump **PATCH**)
- `refactor`: code change that neither fixes a bug nor adds a feature (bump **PATCH**)
- `perf`: performance improvement (bump **PATCH** or **MINOR**)
- `style`: formatting/whitespace changes only (bump **PATCH**)
- `build` / `ci` / `chore` / `revert`: tooling, CI, maintenance, or reverts (bump **PATCH**)

Breaking changes: add `!` after the type/scope (e.g. `v2.0.0 feat!: change config schema`) or include a `BREAKING CHANGE:` footer (bumps **MAJOR**, e.g. `v1.1.0` → `v2.0.0`).

Examples:
```text
v1.1.0 feat(tts): add LRU key selection with persisted cooldowns
v1.1.1 fix(reels): handle missing audio stream gracefully
v1.1.2 test(tts): add cooldown fallback unit tests
v1.1.3 docs: document commit and versioning standards
v2.0.0 feat!: restructure config.yaml schema
```

## 2. Optional Release Tags

You can still mark major milestones with annotated tags matching the commit version:

```bash
git tag -a v1.1.0 -m "v1.1.0: Add TTS LRU key selection and cooldowns"
git push origin v1.1.0
```

## 3. Enable the Commit-Message Hook

A local `commit-msg` hook lives in `.githooks/commit-msg` and rejects commits missing the `vMAJOR.MINOR.PATCH` prefix or Conventional Commit type.

Enable it once per clone:

```bash
git config core.hooksPath .githooks
```
