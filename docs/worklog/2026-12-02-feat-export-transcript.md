---
title: "feat: save or print the text of a video"
date: 2026-12-02
branch: feat/export-transcript
request-source: Claude Code session, 2026-12-02
---

## Request

Download the subtitles of a video, as Markdown or PDF, to print and read them. The app is mainly used on the desktop. Two choices were agreed on: with or without the translation, and with or without the times.

## Changes

- **"Export the text"** on a video's page opens a panel with the two choices and "Save as Markdown", "Save as PDF" (desktop only), and "Print". The text has the title, the link to the video, the channel, and the level on top.
- **Markdown** is written in the page (`transcript.ts`) and downloaded; characters of the subtitles that mean something in Markdown are escaped.
- **PDF and printing** share one print sheet: black on white in any theme, A4, a sentence and its translation kept on one page. It exists only while the panel is open.
- **Desktop**: a first preload script offers the page one function, `savePdf`. The main process answers only the app's own page (not YouTube's player in it), prints the window with `printToPDF`, and asks where to save.
- **Translation**: follows the page's switch, and only translations already on the page are included. Exporting never sends subtitles to the LLM; the panel says to turn "Translation" on, and how many sentences have none.
- **Texts** in all 19 languages (AI translations outside English and Korean), and the READMEs.

Considered and rejected: a PDF library (needs fonts for every script shipped with the app; the browser engine uses the system's). Left out: SRT and plain text, exporting several videos at once, two columns.

## Verification

- `cd frontend && npm test` and `npm run build`; `cd desktop && npm test` and `npx tsc --noEmit`; `cd backend && uv run pytest`: all pass.
- In Electron with the built frontend, the real preload script and `savePdf`, a mocked API, and a stand-in for the save dialog: a 60-sentence video in the dark theme, with Latin, Cyrillic, and Korean text and one missing translation. The Markdown and the 4-page PDF were looked at; the choice for the translation is off with its hint until "Translation" is turned on.
- The desktop app, run from the checkout on macOS, was tried by hand by the requester, who reported that it works.
- Not checked: Windows.
