---
title: "fix: follow the repository to its organization"
date: 2026-12-03
branch: fix/repository-owner
request-source: Claude Code, 2026-12-03
---

## Request

The repository was moved to the `sosmyapp` GitHub organization. Find what still refers to its old place and update it.

## Changes

- The desktop app looks for updates in `sosmyapp/sos-my-language`, and accepts downloads and release pages only from there. The old owner is not accepted as well: GitHub reports the new addresses for every release, earlier ones included.
- The links and badges of both READMEs point to the organization, including those to the other apps of the SOS series, which were moved too.
- Left as they are: the app identifiers, which do not name the owner and must stay for installed apps to be updated, and the copyright holder in `LICENSE`.

Known limit: installed Mac apps up to v0.8.0 accept downloads only from the old address. GitHub redirects their check for a new version, but the downloads it reports are at the new address, so they announce the new version without installing it. It has to be downloaded by hand once, which belongs in the notes of the next release. The redirect lasts only while no repository exists at the old address.

## Verification

- The updater's tests were changed first: three failed with the old address, and passed after the fix.
- Backend: `uv run pytest`, 525 passed (the live tests were not run).
- Frontend: `npm test`, 301 passed; `npm run build` passed.
- Desktop: `npm test`, 54 passed; `npx tsc --noEmit` passed.
- Android: `./gradlew testDebugUnitTest lintDebug` passed.
- GitHub's API reports all four repositories under `sosmyapp`, and the v0.8.0 downloads at the new address. The old API address answers with a redirect.
- `git grep` finds no links to the old owner. An actual update of an installed app was not tried.
