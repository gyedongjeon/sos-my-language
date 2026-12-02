---
title: "feat: show the other SOS apps in Settings"
date: 2026-12-02
branch: feat/more-apps
request-source: Claude Code session, 2026-12-02
---

## Request

Show the other apps of the series in Settings, to lead learners to them, with the list the site serves at `https://sosmy.app/api/v1/apps/<locale>.json`.

## Changes

- **Backend**: `GET /api/other-apps?locale=` reads the site's list (it has no CORS headers, since the apps' backends are meant to ask) and the icons, leaves out this app, and keeps the list in memory until the app is closed. Icons are handed to the page as data addresses, so the page itself asks the site for nothing.
    - The site answers Python's own User-Agent with 403, so the request names the app, as the update check does.
    - An entry that cannot be read, or whose link is not on `https://sosmy.app/`, is left out; an icon from elsewhere is not loaded.
- **Settings**: a "More SOS apps" section after "Recommend this app", in the learner's language. It is left out when the list cannot be loaded, and neither shown nor asked for before a model is set up, when Settings is the welcome page.
- **Links** open in the browser and carry `utm_campaign=app_list`; the parts shared with the recommend link were named first in a commit of their own.
- **Texts** in all 19 languages (AI translations outside English and Korean). The READMEs say what is asked of the site.

Considered and rejected: a list fixed in the app, which would need a release for each new app; keeping the list in the database, not worth it for a section that may be missing offline.

## Verification

- `cd backend && uv run pytest`, `cd frontend && npm test` and `npm run build`: all pass.
- All 19 lists answer 200. The backend's function was run against the live site in Korean, English, and Traditional Chinese: both other apps came, with icons.
- The section was looked at in Electron with the live list in Korean and a mocked API: the link opens outside the app, and without a model the section is not there.
- The desktop app, run from the checkout on macOS with the live list, was tried by hand by the requester, who approved it.
