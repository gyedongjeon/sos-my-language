---
title: "chore: release v0.9.0"
date: 2026-12-03
branch: chore/release-v0.9.0
request-source: Claude Code session, 2026-12-03
---

## Request

Release what was merged since v0.8.0, now that the Android signing key is in the repository's
secrets. The notes should say that installed Mac apps have to be updated by hand once.

## Changes

- The version is raised from `0.8.0` to `0.9.0` in `backend/pyproject.toml`,
  `frontend/package.json`, and `desktop/package.json`, with their lock files. It is a MINOR
  release, because the commits since v0.8.0 include `feat`:
    - An Android app (#26), with videos (#27).
    - A saved word leads back to the video it was saved from (#28).
    - The app looks for updates in the repository's new organization (#30; links in #29).
- `release-notes.sh` says that v0.8.0 and earlier announce a new version but cannot install it, and
  that the `.dmg` has to be installed by hand once. It stays in the notes of later releases, since
  an old app may skip this one.
- Saved data: `saved_words` gets a nullable column `line`, added to existing databases at startup
  and filled where a word's sentence is said once in all the videos.
- Packages: none new for the desktop.

## Verification

- `.github/scripts/check-version.sh v0.9.0`: all packages are at 0.9.0.
- `cd backend && uv run pytest`: 525 passed, 18 live tests deselected.
- `cd frontend && npm test`: 301 passed. `npm run build` succeeded.
- `cd desktop && npm test`: 54 passed. `npx tsc --noEmit` succeeded.
- `cd android && ./gradlew testDebugUnitTest lintDebug assembleRelease` succeeded, without the key:
  the release build was unsigned.
- `release-notes.sh` was run on a stand-in file and prints the added sentences.
- All three Android signing secrets are listed for the repository.
- Not verified:
    - That the secrets fit each other; the Android release job uses them for the first time.
    - The installed apps of this version, which the release workflow builds after the tag is
      pushed.
