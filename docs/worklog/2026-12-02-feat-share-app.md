---
title: Add a link to recommend the app to Settings
date: 2026-12-02
branch: feat/share-app
request-source: Claude Code, 2026-12-02
---

## Request

Let someone who likes the app recommend it to others from a place such as Settings, with a link to the app's page on sosmy.app, tagged as needed for the site's Google Analytics.

## Changes

- Settings has a "Recommend this app" section with a button that copies the link. The plain address is shown next to it, to copy by hand if copying fails.
- The link leads to the site in the learner's language. All 19 languages have a page there; the Chinese ones are named by script (`zh-hans`, `zh-hant`).
- The link carries `utm_source=sos-my-language`, `utm_medium=referral`, and `utm_campaign=app_share`. Links opened from a messenger often carry no referrer, so without these the visits would count as direct. `referral` is a medium GA4 sorts into a default channel. No identifier of the learner is included, and the app has no analytics of its own.
- The desktop app allows `clipboard-sanitized-write`, which its permission handler denied. The allowed permissions moved to `desktop/src/permissions.ts` to be tested.
- Rejected: buttons for social networks (they differ by country) and `navigator.share` (unevenly supported on the desktop).
- Texts in all 19 languages; all but English and Korean are AI translations.

## Verification

- Frontend `npm test` (263) and `npm run build`; desktop `npm test` (51) and `npx tsc --noEmit`; backend `uv run pytest` (376).
- All 19 addresses answer 200 on the live site.
- A minimal Electron page: `clipboard.writeText` asks for `clipboard-sanitized-write`, is refused when denied, and works when allowed.
- The Settings page in an Electron window, in Korean: the button hands the tagged Korean link to the clipboard call (stubbed), and a refused copy shows the note to copy by hand.
- Not checked: the packaged app.
