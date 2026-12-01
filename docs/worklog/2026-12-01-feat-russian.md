---
title: "feat: add Russian as a language to practise"
date: 2026-12-01
branch: feat/russian
request-source: Claude Code session, 2026-12-01
---

## Request

Add Russian as a new language that can be practised, next to English, German, and Korean.

## Changes

- **Russian package** (`backend/app/languages/russian/`), listed in `languages/__init__.py`:
  - Code `ru`, locale `ru-RU`, the multilingual Whisper `small` model, subtitles `ru`/`ru-RU`.
  - An opening line for each of the 40 built-in topics.
  - 100 sentence patterns (20/20/20/20/12/8 from A1 to C2, the same split as the other
    languages). They are placed by the ТРКИ levels (ТЭУ to ТРКИ-4), read as A1 to C2. Cases and
    aspect are named in English in a formula ("+ genitive", "perfective").
  - How the partner speaks to the learner: "ты" or "вы" as the situation calls for.
  - **Gender**: Russian marks a man or a woman in the past tense and in short adjectives
    ("ты пришёл", "ты пришла"). The openers are worded so they need neither, for the learner and
    for the partner, so they fit any voice. The partner is told to keep to such words until the
    learner shows which they are.
  - "ё" is heard as "е", since most print and speech recognition leave out its dots. Small
    numbers said as words are heard as figures ("три" as "3"; "одна", "одно", and "две" too).
  - Common abbreviations ("т.е.", "ул.", "г.", ...) do not end a sentence of a video.
- **Voices**: Piper's four Russian voices, all in medium quality, ~63 MB each: Irina (female,
  the default), Denis, Dmitri, and Ruslan (male). No new voice engine was needed.
- **Explanations written in Russian**: `own_language.SCRIPTS` already knew Cyrillic, so an
  explanation written mostly in Russian is now caught for a learner whose language is in other
  letters. Ukrainian, written in the same letters, cannot be told from it.
- **Page texts**: 7 of the patterns' "use" notes were new. They were added to all 18
  `content.<language>.json` files, translated by AI like the rest of those files. The other 93
  notes reuse ones the other languages already had.
- **README**, **README.ko.md**, and **AGENTS.md**: Russian among the languages, its download
  size, its voices, how it is heard, and the note on gender.

## Verification

- `cd backend && uv run pytest`: 366 passed. New tests:
  - `tests/test_languages.py`:
    - `test_the_russian_partner_is_told_when_to_say_ty_or_vy`
    - `test_the_built_in_topics_open_in_russian`
    - `test_russian_yo_is_heard_as_ye_and_numbers_as_figures`
    - `test_a_russian_abbreviation_does_not_end_a_sentence`
    - `test_russian_lines_are_read_by_a_russian_piper_voice`
  - `tests/test_own_language.py`: `test_an_explanation_in_russian_is_known_when_practising_russian`
  - The checks that apply to every language now also cover Russian: openers for every topic,
    patterns at every level, voices, and page texts in every content file.
  - Each new test was run before the package existed and failed for the expected reason
    (`Unknown language: ru`).
- `cd frontend && npm test`: 257 passed. `npm run build` passed.
- The file sizes in `russian/__init__.py` match the listing of Piper's collection at `v1.0.0`.
- With the real `ru_RU-irina-medium` voice, downloaded into a scratch folder, Piper read the
  sample line and produced a 22.05 kHz WAV of 3.7 s. Nobody has listened to it yet.
- The patterns and openers were written by AI and have not been checked by a native speaker.
