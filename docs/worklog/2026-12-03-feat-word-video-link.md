---
title: "feat: lead from a saved word back to its video"
date: 2026-12-03
branch: feat/word-video-link
request-source: Claude Code, 2026-12-03
---

## Request

When a word is saved from a video, make it possible to go back to that video.

## Changes

- **Backend**: `saved_words` has a `line`, the sentence of a video a word was saved from, as patterns of the learner's own have. `POST /api/words` takes it, and the words are listed with the video's id and title and the sentence's place and time. It is left out when the sentence is gone, is another one, or is of a language other than the one practised. A word outlives its video, without the link.
- **Existing databases**: the column is added when the app starts. Words saved before get their sentence by its text, where it is said once in all videos of that language; otherwise they stay without a link.
- **Pages**: on the Words page, a word saved from a video has a link with the video's title and the time, which opens the video at the sentence. Saved again without its video, a word keeps the link. A video opened at a sentence (from a word, the search, or a pattern) now shows it just below the video; it was at the lower edge of the screen, cut off on a phone.
- A video deleted and added again is another one: words saved from it before stay without a link.

## Verification

- `test_word_video.py` and the new test in `lookup.test.ts` were run first without the code and failed. Backend `uv run pytest` (over the bridge as on Android as well); frontend `npm test`, `npm run build`; Android unit tests, lint, and debug build.
- The built pages in a headless Chrome at 411×836 and 1100×800, with the backend on a temporary data folder and without YouTube: a word saved in a video, its link on the Words page, the video opened with the sentence in sight just below it, and back to the Words page.
- One run of that check was started on the development data (`backend/data`) by mistake. It held no words, videos, or conversations; the new column was added and the language for explanations was set to English.
- Not checked: on a phone, with a playing video, and the database of an installed app being changed.
