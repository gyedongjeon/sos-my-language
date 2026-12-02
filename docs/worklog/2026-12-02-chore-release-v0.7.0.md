---
title: "chore: release v0.7.0"
date: 2026-12-02
branch: chore/release-v0.7.0
request-source: Claude Code session, 2026-12-02
---

## Request

Release what was merged since v0.6.0, so the installed app gets it: Spanish as a language to
practise, and a link to recommend the app.

## Changes

- The version is raised from `0.6.0` to `0.7.0` in `backend/pyproject.toml`,
  `frontend/package.json`, and `desktop/package.json`, with their lock files. It is a MINOR
  release, because the commits since v0.6.0 include `feat`:
    - Spanish as a fifth language to practise, with opening lines for the built-in topics, 100
      sentence patterns, "tú" or "usted" as the situation calls for, and openers that need no
      gender for the learner (#20).
    - Spanish is read aloud by five of Piper's Spanish voices (#20).
    - Spanish accents that only tell apart words that sound the same are not heard, and "¿" and
      "¡" are treated like other punctuation (#20).
    - "Recommend this app" under Settings copies a link to the app's page on sosmy.app, with
      `utm_` parameters that name the app and no learner. The desktop app allows its page to
      write to the clipboard (#21).
- Saved data: no new tables. Rows for Spanish carry `es` in the existing `target` column, and
  nothing that was saved before changes.
- Packages: none new.

## Verification

- `.github/scripts/check-version.sh v0.7.0`: all packages are at 0.7.0.
- `cd backend && uv run pytest`: 376 passed, 18 live tests deselected.
- `cd frontend && npm test`: 263 passed. `npm run build` succeeded.
- `cd desktop && npm test`: 51 passed. `npx tsc --noEmit` succeeded.
- Not verified:
    - The installed apps of this version, which the release workflow builds after the tag is
      pushed.
    - The update from an installed v0.6.0 to this version.
