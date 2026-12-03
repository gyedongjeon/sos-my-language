---
title: "feat: add videos to the Android app"
date: 2026-12-03
branch: feat/android-videos
request-source: Claude Code, 2026-12-03
---

## Request

Add watching videos to the Android app, after its first version left them out, and keep the tests from ever emptying a real data folder. Tried on a phone, words were hard to choose, the button to save a word was out of reach, and the menu took two lines; these are to be fixed as well.

## Changes

- **Tests**: `conftest.py` stops the run when the data folder or the built pages are not those of the tests. While a failing CI test was being looked into, a pytest plugin had imported the app before `conftest.py`, and the tests emptied the development data (`backend/data`) and the built pages. `test_isolation.py` reproduces this on a folder of its own.
- **Backend**: the routes of the videos, their translations, and similar videos take what they need from `web.py` and are in `bridge.py`; `plain.py` takes decimal numbers. The tests of the videos run over the bridge as well. `youtube_transcript_api` is imported when subtitles are read, so the app does not load it at the start.
- **Packages on Android**: `youtube-transcript-api`, `yt-dlp`, and what they need are installed by the build in the versions of `uv.lock`, so that they cannot drift from the desktop's. All but charset-normalizer are Python alone; that one has a build for Android. The APK grows from 25 to 33 MB. Their licenses are added to the notices.
- **App**: a sentence may be played by the pages' own buttons, and a video stops when the app leaves the screen.
- **Pages**: Videos is in the menu. Saving the sentences to a file and printing them are left out, since a WebView does neither by itself. "This computer" is "this device" in the note on subtitles, in all 19 languages (AI translations outside English and Korean).
- **Choosing a word**: a word held for longer than about 0.6 seconds was selected as text by Android, and no click followed. A finger or pen held on a word now looks it up, and on touch screens words cannot be selected as text, so they cannot be copied by a long press.
- **Card of a word**: a long explanation pushed the button to save the word off the screen. As in `sos-my-feed` (`wordPlace.ts`), on a phone the card is now a sheet along the bottom or top, at most half as high as the screen; held sideways, a panel on a side. The explanation scrolls and the button stays, larger on touch screens. Scrolling inside the card does not close it; a change of the window's width does.
- **Menu**: below 1024 px it is behind a button, so the bar stays one line; on narrow phones the name is shortened to "SOS". The card of a word and the menu share the phone's back button (`back.ts`). The button's name is in all 19 languages.
- Topics from a link are still left out: reading a page needs lxml.
- As on the desktop, YouTube's player script runs in the page itself, which on Android holds the message port to the backend.

## Verification

- Backend `uv run pytest`; frontend `npm test`, `npm run build`; desktop tests and type check; Android unit tests, lint, and debug build. `MainActivity.kt` and the pages shown have no automated tests.
- On a phone (Android 13), by remote control of its WebView: a video added with its 151 sentences in 3 seconds, one sentence played and stopped at its end, playing on, half speed, stopped and still stopped after leaving the app and coming back, stopped and left by the back button, "Say it after" listening with nothing said, a video that does not exist refused.
- On the same phone, searching YouTube with yt-dlp, called directly by a temporary test that is not part of this change.
- On the phone, before the fix: a touch of up to 520 ms looked a word up, one of 700 ms selected its text. The same fix put into the running page looked it up at every length up to 2 seconds. The app with the fixes was then tried by the requester, who confirmed them.
- The built pages in a headless Chrome with made-up answers: a very long explanation at 411×836, 360×640, and 1100×800 scrolled without closing and the word saved; the bar was one line at widths from 320 to 1280 px in several languages, also with larger letters, and the menu closed in each way but by a tap on a video.
- `press.test.ts`, `wordPlace.test.ts`, and `back.test.ts` were run first without the code and failed. The components have no automated tests.
- Not checked: the card on a phone held sideways (on a video's page the video then leaves hardly any room for the sentences), whether the sound is good to the ear, shadowing with a voice, what asks a model on the phone, which had none set up (levels, translations, punctuation, suggestions as a whole, patterns from a sentence), videos in other languages than English, full screen, YouTube's own links, other Android versions, and a signed release build.
