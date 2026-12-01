---
title: "feat: add Spanish as a language to practise"
date: 2026-12-01
branch: feat/spanish
request-source: Claude Code session, 2026-12-01
---

## Request

Add Spanish as a new language that can be practised, next to English, German, Korean, and Russian.

## Changes

- **Spanish package** (`backend/app/languages/spanish/`), listed in `languages/__init__.py`:
  - Code `es`, locale `es-ES`, the multilingual Whisper `small` model, subtitles
    `es`/`es-ES`/`es-419`/`es-MX`/`es-US`.
  - An opening line for each of the 40 built-in topics.
  - 100 sentence patterns (20/20/20/20/12/8 from A1 to C2, the same split as the other
    languages), placed by the Plan Curricular of the Instituto Cervantes. Moods and tenses are
    named in English in a formula ("+ subjunctive", "imperfect").
  - How the partner speaks to the learner: "tú" or "usted" as the situation calls for.
  - **Gender**: Spanish marks a man or a woman in adjectives said of the learner ("¿Estás
    cansado/cansada?"). The openers need no such word, and the partner is told to keep to such
    words until the learner shows which they are, as for Russian.
  - An accent that only tells apart words that sound the same is not heard ("tú" as "tu", "sí"
    as "si", "qué" as "que"), since speech recognition often gets it wrong. Every other accent
    marks a stress that is heard and can change the meaning ("hablo" and "habló", "esta" and
    "está"), so it counts, and so do "ñ" and "ü". Accents written as two characters (NFD) are
    read as one. Small numbers said as words are heard as figures ("tres" as "3"); "un" and
    "una" are not, so an article of the wrong gender counts.
  - Common abbreviations ("Sra.", "Avda.", "p. ej.", "Vd.", "etc.", ...) do not end a sentence of
    a video, also when they open a question ("¿Vd. viene?").
- **"¿" and "¡"** (and «», „, ‹›) are now stripped from the edges of a word like other
  punctuation: in `conversation._spoken`, so "¿Tú también vienes?" equals "Tu también vienes"
  and a correction that only adds them is dropped; and in `videos.MARKS`, so that when automatic
  subtitles are punctuated, a word that opens a question still matches the word said, and keeps
  the "¿" the model put before it.
- **Voices**: five of Piper's Spanish voices with one speaker: Claude (from Mexico, female, high,
  the default), Daniela (from Argentina, female, high), Davefx (from Spain, male, medium), Ald
  (from Mexico, male, medium), and Carlfm (from Spain, male, x_low). Kokoro has Spanish voices
  but reads Spanish less well; no new voice engine was needed.
- **Page texts**: every pattern note was one the other languages already had. "from Spain",
  "from Mexico", and "from Argentina", said of a voice, were added to all 18
  `content.<language>.json` files, translated by AI like the rest of those files.
- **Explanations in the language practised**: Spanish is written in Latin letters, so an
  explanation written in Spanish cannot be told from one in another Latin-letter language and is
  left to the prompt, as with German.
- **README**, **README.ko.md**, and **AGENTS.md**: Spanish among the languages, its download
  size, its voices, how it is heard, and the note on gender.

## Verification

- `cd backend && uv run pytest`: 376 passed. New tests in `tests/test_languages.py`:
  - `test_the_spanish_partner_is_told_when_to_say_tu_or_usted`
  - `test_the_built_in_topics_open_in_spanish`
  - `test_spanish_accents_and_opening_marks_are_not_heard_and_numbers_are_figures`
  - `test_a_spanish_accent_that_is_heard_counts`
  - `test_a_spanish_article_of_the_wrong_gender_counts`
  - `test_a_spanish_abbreviation_does_not_end_a_sentence`
  - `test_spanish_lines_are_read_by_a_spanish_piper_voice`
  - and in `tests/test_punctuation.py`: `test_the_marks_a_spanish_question_opens_with_are_kept`
  - The checks that apply to every language now also cover Spanish: openers for every topic,
    patterns at every level, voices, and page texts in every content file.
  - Each new test was run before the package existed and failed for the expected reason
    (`Unknown language: es`); the accent test then failed on "¿" until `_spoken` stripped it.
- `cd frontend && npm test`: 257 passed. `npm run build` passed.
- The file sizes in `spanish/__init__.py` match the listing of Piper's collection at `v1.0.0`.
- With the real `es_MX-claude-high` voice, downloaded into a scratch folder, Piper read the
  sample line and produced a 22.05 kHz WAV of 3.5 s. Nobody has listened to it yet.
- The patterns and openers were written by AI and have not been checked by a native speaker.
