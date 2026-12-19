# Contributing & Versioning Guide

This repository follows **Conventional Commits** for commit messages and **Semantic Versioning (`vMAJOR.MINOR.PATCH`)** for Git release tags.

## 1. Commit Message Format

```text
<type>(<optional scope>): <short imperative summary>
```

Allowed types:
- `feat`: new feature (bumps **MINOR**, e.g. `v1.0.0` → `v1.1.0`)
- `fix`: bug fix (bumps **PATCH**, e.g. `v1.0.0` → `v1.0.1`)
- `docs`: documentation only
- `test`: adding or updating tests
- `refactor`: code change that neither fixes a bug nor adds a feature
- `perf`: performance improvement
- `style`: formatting/whitespace changes only
- `build` / `ci` / `chore` / `revert`: tooling, CI, maintenance, or reverts

Breaking changes: add `!` after the type/scope (e.g. `feat!: change config schema`) or include a `BREAKING CHANGE:` footer (bumps **MAJOR**, e.g. `v1.1.0` → `v2.0.0`).

Examples:
```text
feat(tts): add LRU key selection with persisted cooldowns
fix(reels): handle missing audio stream gracefully
test(tts): add cooldown fallback unit tests
docs: document commit and versioning standards
chore: remove outdated backlog doc
```

## 2. Release Tags (SemVer)

Create annotated tags at release milestones:

```bash
git tag -a v1.0.0 -m "v1.0.0: Initial versioned release"
git push origin v1.0.0
```

Tag bump rules:
- **PATCH** (`v1.0.1`): `fix:` commits and minor non-breaking patches
- **MINOR** (`v1.1.0`): `feat:` commits (backward-compatible)
- **MAJOR** (`v2.0.0`): breaking changes (`feat!:`, `BREAKING CHANGE:`)

## 3. Enable the Commit-Message Hook

A local `commit-msg` hook lives in `.githooks/commit-msg` and rejects non-conforming commit messages.

Enable it once per clone:

```bash
git config core.hooksPath .githooks
```
