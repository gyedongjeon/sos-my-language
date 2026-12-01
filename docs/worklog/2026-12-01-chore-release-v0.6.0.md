---
title: "chore: release v0.6.0"
date: 2026-12-01
branch: chore/release-v0.6.0
request-source: Claude Code session, 2026-12-01
---

## Request

Release what was merged since v0.5.0, so the installed app gets it: Russian as a language to
practise.

## Changes

- The version is raised from `0.5.0` to `0.6.0` in `backend/pyproject.toml`,
  `frontend/package.json`, and `desktop/package.json`, with their lock files. It is a MINOR
  release, because the commits since v0.5.0 include `feat`:
    - Russian as a fourth language to practise, with opening lines for the built-in topics, 100
      sentence patterns, "ты" or "вы" as the situation calls for, and openers that need no
      gender for the learner or the partner (#18).
    - Russian is read aloud by Piper's four Russian voices (~63 MB each), downloaded the first
      time Russian is practised or a voice is chosen (#18).
    - "ё" is heard as "е", and an explanation written in Russian is sent back to be translated
      when the learner's own language uses other letters (#18).
- Saved data: no new tables. Rows for Russian carry `ru` in the existing `target` column, and
  nothing that was saved before changes.
- Packages: none new. Piper is already installed for German.

## Verification

- `.github/scripts/check-version.sh v0.6.0`: all packages are at 0.6.0.
- `cd backend && uv run pytest`: 366 passed, 18 live tests deselected.
- `cd frontend && npm test`: 257 passed. `npm run build` succeeded.
- `cd desktop && npm test`: 48 passed. `npx tsc --noEmit` succeeded.
- Not verified:
    - The installed apps of this version, which the release workflow builds after the tag is
      pushed.
    - The update from an installed v0.5.0 to this version.
