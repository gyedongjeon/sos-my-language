---
title: "feat: add videos to the Android app"
date: 2026-12-03
branch: feat/android-videos
request-source: Claude Code, 2026-12-03
---

## Request

Add watching videos to the Android app, after its first version left them out, and keep the tests from ever emptying a real data folder.

## Changes

- **Tests**: `conftest.py` stops the run when the data folder or the built pages are not those of the tests. While a failing CI test was being looked into, a pytest plugin had imported the app before `conftest.py`, and the tests emptied the development data (`backend/data`) and the built pages. `test_isolation.py` reproduces this on a folder of its own.
- **Backend**: the routes of the videos, their translations, and similar videos take what they need from `web.py` and are in `bridge.py`; `plain.py` takes decimal numbers. The tests of the videos run over the bridge as well. `youtube_transcript_api` is imported when subtitles are read, so the app does not load it at the start.
- **Packages on Android**: `youtube-transcript-api`, `yt-dlp`, and what they need are installed by the build in the versions of `uv.lock`, so that they cannot drift from the desktop's. All but charset-normalizer are Python alone; that one has a build for Android. The APK grows from 25 to 33 MB. Their licenses are added to the notices.
- **App**: a sentence may be played by the pages' own buttons, and a video stops when the app leaves the screen.
- **Pages**: Videos is in the menu. Saving the sentences to a file and printing them are left out, since a WebView does neither by itself. "This computer" is "this device" in the note on subtitles, in all 19 languages (AI translations outside English and Korean).
- Topics from a link are still left out: reading a page needs lxml.
- As on the desktop, YouTube's player script runs in the page itself, which on Android holds the message port to the backend.

## Verification

- Backend `uv run pytest`; frontend `npm test`, `npm run build`; desktop tests and type check; Android unit tests, lint, and debug build. `MainActivity.kt` and the pages shown have no automated tests.
- On a phone (Android 13), by remote control of its WebView: a video added with its 151 sentences in 3 seconds, one sentence played and stopped at its end, playing on, half speed, stopped and still stopped after leaving the app and coming back, stopped and left by the back button, "Say it after" listening with nothing said, a video that does not exist refused.
- On the same phone, searching YouTube with yt-dlp, called directly by a temporary test that is not part of this change.
- Not checked: whether the sound is good to the ear, shadowing with a voice, what asks a model on the phone, which had none set up (levels, translations, punctuation, suggestions as a whole, patterns from a sentence), videos in other languages than English, full screen, YouTube's own links, other Android versions, and a signed release build.
