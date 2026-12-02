---
title: "chore: release v0.8.0"
date: 2026-12-02
branch: chore/release-v0.8.0
request-source: Claude Code session, 2026-12-02
---

## Request

Release what was merged since v0.7.0, so the installed app gets it: saving or printing the text of
a video, and the list of the other SOS apps.

## Changes

- The version is raised from `0.7.0` to `0.8.0` in `backend/pyproject.toml`,
  `frontend/package.json`, and `desktop/package.json`, with their lock files. It is a MINOR
  release, because the commits since v0.7.0 include `feat`:
    - The text of a video can be saved as Markdown or PDF, or printed, with or without the times
      and the translation. The desktop app gets its first preload script, for saving the PDF (#23).
    - Settings shows the other SOS apps, from the list on sosmy.app (#24).
- Saved data: no new tables, and nothing that was saved before changes.
- Packages: none new.

## Verification

- CI on `main` at `86ea24c` (run 46943289764): all jobs passed, including Windows (backend, server
  start, installer). It was started by hand: #24 was merged without a CI run during a GitHub
  outage, and the Windows job of #23 had failed on a file in use while a test was set up.
- `.github/scripts/check-version.sh v0.8.0`: all packages are at 0.8.0.
- `cd backend && uv run pytest`: 397 passed, 18 live tests deselected.
- `cd frontend && npm test`: 276 passed. `npm run build` succeeded.
- `cd desktop && npm test`: 54 passed. `npx tsc --noEmit` succeeded.
- Not verified:
    - The installed apps of this version, which the release workflow builds after the tag is
      pushed.
    - The update from an installed v0.7.0 to this version.
    - Saving a PDF and printing on Windows by hand.
