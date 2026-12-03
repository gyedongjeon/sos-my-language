# SOS My Language

**English** | [한국어](README.ko.md)

[![Release](https://img.shields.io/github/v/release/gyedongjeon/sos-my-language)](https://github.com/gyedongjeon/sos-my-language/releases/latest)
[![CI](https://github.com/gyedongjeon/sos-my-language/actions/workflows/ci.yml/badge.svg)](https://github.com/gyedongjeon/sos-my-language/actions/workflows/ci.yml)
[![License: MIT](https://img.shields.io/badge/license-MIT-blue)](LICENSE)

Stuck for words? An app for practising **speaking a language you are learning**, running on your
own machine. Choose the language (**English**, **German**, **Korean**, **Russian**, or **Spanish** so far), pick a topic, talk it
through out loud with an AI partner that answers by voice, and get what you said fixed as you go.

![A conversation in SOS My Language: what you said, its correction, and your partner's next line](docs/images/conversation.png)

Part of the SOS series, next to [SOS My Interview](https://github.com/gyedongjeon/sos-my-interview).
It brings together [SOS My English](https://github.com/gyedongjeon/sos-my-english) and
[SOS My German](https://github.com/gyedongjeon/sos-my-german), which each taught one language.

## Features
- **Several languages in one app**: choose the language to practise on the first start, and go over to another at any time from the navigation bar. Each language has its own topics, videos, patterns, corrections, history, voices, and speech recognition, and what you did in one is kept while you practise another.
- **Speaking first**: you answer by voice, not by typing; what you said is transcribed for you.
- **Listening first**: your partner's reply is read aloud, and its text stays hidden until you ask for it.
- **Corrections as you go**: after each thing you say, the most valuable fix is shown with the better sentence and why, and you can hear the better sentence.
- **How clearly you spoke**: each line shows a clarity score, the words that were hard to recognize, and your pace.
- **A summary at the end**: wrap a conversation up to see how it went: what you did well, what to work on next, and a few expressions worth trying next time.
- **40 topics in 9 categories**: everyday chat, work, school, shopping, food, travel, services, home, and giving your opinion.
- **Sentence patterns by level**: 100 patterns from A1 to C2. You see a sentence in your own language and say it in the language you practise, five sentences a round, and each one is checked.
- **Study with YouTube videos**: paste a link and listen to the video one sentence at a time or straight through, with repeat, slower speeds, the text hidden or shown, and a translation into your language turned on or off. Save its text as Markdown or PDF, or print it. Say a sentence after the speaker to see which words came through, and search all your videos for a phrase to hear how it is used. Mark an expression in a sentence to turn it into a pattern of your own and practise it. Videos are tagged with a level from A1 to C2 and can be listed level by level, and a video can suggest others like it at a similar level.
- **Your own topics**: add the situations you need (a job interview, renting a car, a call with a client) next to the built-in ones.
- **Practise your corrections**: every fix is collected on the Corrections page, where you say the better sentence aloud until it comes out right.
- **Tap a word, keep it**: tap a word in a correction or in your partner's lines to see what it means in that sentence, explained in your language. Save it, and it is kept on the Words page with its sentence; a word saved from a video leads back to its place in it.
- **History**: every conversation is saved as you have it, with its corrections, so you can read it and hear it again.
- **In your language**: corrections are explained in Korean, Japanese, Chinese, Spanish, and more, while the conversation stays in the language you practise. The pages themselves (menus, buttons, the built-in topics, what each pattern is for) are shown in your language too. Outside English and Korean they were translated by AI and have not been checked by a native speaker.
- **Topics from what you read**: paste a link to an article or a speech, or its text, and get a topic to discuss it, with a short summary to talk from.
- **Private by default**: on the desktop, speech-to-text and your partner's voice run locally (for Android see [below](#android)), and your data stays on your computer. Only the text of the conversation, and a text or page you make a topic from, goes to the LLM provider you choose, with your own API key. Videos are streamed from YouTube; a part of a video's subtitles is sent to estimate its level and to find videos like it, all of them when they have no punctuation, and a sentence you make a pattern from. Turning on a video's translation sends all its subtitles. Opening Settings loads the list of the other SOS apps from sosmy.app, which says nothing about you but, like any request, shows it your IP address.

The app runs locally for a single user; there is no account, server, or deployment.

## Install
Installers for **Apple Silicon Macs**, **64-bit Windows**, and **Android** are attached to each
[release](https://github.com/gyedongjeon/sos-my-language/releases/latest).

### macOS

1. Download the `.dmg`, open it, and drag the app to Applications.
2. The build is not signed with an Apple developer certificate, so macOS blocks it at first. Run
   this once in Terminal, then open the app:
   ```bash
   xattr -cr "/Applications/SOS My Language.app"
   ```
3. The first launch downloads Python and the Python packages (~450 MB), so it needs an internet
   connection and can take a few minutes. Allow microphone access when asked.
4. Once you have chosen a language, its speech models (~830 MB for English, ~600 MB for German, ~880 MB for Korean,
   ~550 MB for Russian or Spanish) are downloaded once in the background, with their progress shown at the top of the page. You
   can use the app meanwhile. The models of another language are downloaded the first time you
   go over to it.

Nothing else has to be installed, because the app ships its own [uv](https://docs.astral.sh/uv/).

### Windows
1. Download `SOS-My-Language-Setup-<version>.exe` and run it. It installs for your user account
   only and needs no administrator rights.
2. The installer is not signed, so Windows shows "Windows protected your PC". Choose
   **More info**, then **Run anyway**.
3. The first launch downloads the Python packages (Python itself comes with the installer), and then the speech models, as
   on macOS. Allow microphone access for desktop apps in Windows' privacy settings if the app
   cannot hear you.

The Windows app has been tried far less than the macOS one: once, in a Windows 11 virtual
machine (installing, the first launch, and speaking), beside the automated checks. Please open
an issue if something does not work.

### Android
For Android 8.0 or later on a 64-bit ARM phone, from the first release that lists an `.apk` file.

1. Download the `.apk` file on the phone and open it.
2. Android asks whether to allow installing from your browser or file manager: allow it, then install.

The Android app runs on the phone alone, without a computer, and differs from the desktop app:

- It listens and speaks with the phone's own speech recognition and voices, so no speech models
  are downloaded. Speech is recognized on the phone where it can be; where the phone has no
  recognition of its own for the language, **your voice is sent to the service set up on it, such
  as Google's**. Which languages work depends on the phone. There is no clarity score or pace.
- A topic cannot be made from a link yet, only from pasted text, and the sentences of a video cannot be
  saved to a file or printed.
- The AI model is one of Google Gemini, Anthropic Claude, OpenAI, or OpenRouter, as LiteLLM does
  not run on Android.
- It does not look for new versions: install a newer `.apk` over it, and your data is kept. Its
  data is removed with the app and is not part of Android's backups.

On Intel Macs and Linux there is no installer yet; [run it from source](#run-from-source).

### Where files are kept, and uninstalling
Everything the installed app puts on disk is in one folder,
`~/Library/Application Support/SOS My Language/` (on Windows, `%APPDATA%\SOS My Language\`):

- `data/` — your conversations, settings, and the speech models
- `venv/`, `uv-cache/`, `python/` — the Python packages and Python itself, set up on the first launch

To back up or move your conversations, copy `data/`. Nothing is written to shared caches such
as `~/.cache`. Deleting the app leaves this folder in
place, so to uninstall completely, move the app to the Trash and then delete that folder.

### Updates
The installed app asks GitHub for the latest release when it starts. When there is a newer one,
it offers to update: one click downloads it, replaces the app, and opens it again, with your
settings kept. You can also choose **SOS My Language → Check for Updates…**.

- The download is checked against the SHA-256 that GitHub reports for the release file, and only
  files from this repository's releases are accepted. The app is not signed by Apple, so that
  check, not an Apple signature, is what the update relies on.
- After an update macOS may ask for microphone access again.
- If the app cannot replace itself (for example, it was not moved to Applications), it opens the
  download page instead.
- On Windows the app tells you about a new version and opens the download page; run the new
  installer over the old version. Your data is kept.

## First setup
The first thing the app asks is **which language you want to practise**. Nothing is downloaded
before you choose. It then opens on the Settings page.

![The first start of SOS My Language: choosing between English and German](docs/images/language.png)

1. **Your language**: pick the language the pages are shown in and your corrections are explained
   in. It starts from your system language. **Appearance**, the card after it, follows your system's
   light or dark mode, or keeps the pages light or dark.
2. **AI model and API key**: choose a provider and model and paste that provider's API key. It is
   saved and checked with a test request.

Under Settings you can also choose your partner's voice (see [Text-to-speech](#text-to-speech))
and the language to practise (see [Languages](#languages)).

Replies and corrections are written by an LLM through
[LiteLLM](https://docs.litellm.ai/docs/providers), so any supported provider works (Gemini,
Claude, OpenAI, OpenRouter, a local Ollama model, ...). Both settings can be changed any time
under Settings. The key is stored in the local database (`app.db`), is never shown again in the
UI, and is sent only to the chosen provider.

## How it works
![The home page of SOS My Language, with the list of topics and the language being practised](docs/images/home.png)

### Languages
The app teaches English, German, Korean, Russian, and Spanish. The language being practised decides what your partner
speaks and corrects, which voice reads the lines, how your speech is recognized, which
subtitles a video is saved with, and which sentence patterns are listed. Choose it on the first
start; change it with the selector next to the app's name, or under Settings.

- Topics, videos, patterns (with your progress on them), the history, and the corrections are
  kept for each language, and only those of the language being practised are shown. The same
  video can be saved for two languages, each with that language's subtitles.
- The model, its API key, and your own language are the same for every language. The
  partner's voice is chosen for each language.
- The pages, the titles and situations of the built-in topics, and what each pattern is for are
  shown in your own language (see [Your language](#your-language)), whichever language is
  practised. The names of the slots in a pattern ("+ infinitive") stay in English, and a Korean
  pattern is written in the usual notation of Korean grammar ("V-(으)ㄹ 수 있어요": V a verb, A an
  adjective, N a noun).
- Russian marks whether a man or a woman is spoken of in the past tense and in short adjectives
  ("ты пришёл", "ты пришла"). The built-in topics open in words that need neither, and the
  partner is told to keep to such words until you show which you are. Spanish does the same for
  adjectives said of you ("¿Estás cansado?", "¿Estás cansada?").

To add a language, see [Adding a language](#adding-a-language).

### Recommending the app
"Recommend this app" under Settings copies a link to the app's page on
[sosmy.app](https://sosmy.app/language/) in your language. The link carries `utm_` parameters that
tell the site's analytics the visit came from the app; nothing in it says who shared it, and the
app itself sends nothing.

### Other SOS apps
Settings also shows the other apps of the series, in your language. The backend reads the list
and the icons from `https://sosmy.app/api/v1/apps/<locale>.json`, once per language until the app
is closed, so a new app appears without an update of this one. The request carries no cookies and
no identifier, only the app's name. Nothing is asked before a model is set up, and without a
connection the section is left out. The links carry the same kind of `utm_` parameters, with
`utm_campaign=app_list`.

### Your language
"Your language" under Settings is the language you read: corrections, reviews, pattern notes,
and translations of a video are written in it by the LLM, and the pages are shown in it. It
starts from the browser's language. The pages are written in every language that can be chosen.
English and Korean were written by hand; the others were translated by AI and have not been
checked by a native speaker, so a text may read a little oddly (corrections are welcome).

- What is shown in your language: menus, buttons, and notes; the built-in topics' titles and
  situations and the categories; what each built-in pattern is for; what is said of a voice.
- What is not: messages from the backend when something fails (no subtitles, a rejected API
  key, ...), which are in English; the dialogs of the desktop app (updates, the microphone);
  topics and patterns you made yourself, which stay as you or the LLM wrote them.
- The situation of a built-in topic is sent to the LLM in English whatever is shown.
- After lines in the language practised, the LLM sometimes explains a correction in that
  language instead of yours (about one in ten with German and a small model). An explanation of a
  correction or of a pattern sentence is therefore checked by its letters, and one that is not
  in your language is sent back once to be translated. This works where your language is written
  differently from the one practised (Korean, Japanese, Chinese, Russian, Ukrainian, Thai, Hindi,
  Bengali), and when Korean or Russian is practised, whose letters give away an explanation written
  mostly in them (quoting it is fine; Ukrainian, written in the same letters as Russian, cannot
  be told from it). Between two languages in Latin letters it cannot be told and
  is left to the prompt.

To add a language for the pages, see [Adding a language for the pages](#adding-a-language-for-the-pages).

### Conversation
Each topic sets a situation (small talk, ordering at a café, a meeting at work, ...) and an
opening line. The home page shows the built-in topics one category at a time; the ones under
Opinions have no role to play and ask you to talk at more length about what you think. After each thing you say, the LLM gets the conversation so far and returns your
partner's next line together with at most one correction of what you just said.

Besides the built-in topics you can add your own on the home page: a title and the situation
(who your partner is and what you talk about, in any language). Your partner's first line can be
typed in or left empty, in which case the LLM writes it. An own topic can be deleted; the
conversations held on it stay in History.

A topic can also be made from something you read: choose "From a link or text" and paste a
link or the text itself, in any language. A link is opened by the app on your computer and the
page's readable text is taken from it ([trafilatura](https://github.com/adbar/trafilatura));
pages that need a login or load their text with JavaScript cannot be read, and links to videos
are refused, so paste the text or the transcript instead. The LLM writes a title, your
partner's first line, and a summary of at most eight sentences in the language you practise. Only that
summary is kept: your partner knows it during the conversation, and you can open it on the
practice page. The text itself is not stored, and at most 30,000 characters of it are used.

Each line is saved in the local database as it is said, so a conversation is on the History
page even if the app is closed in the middle of it. A conversation can be deleted there.

**Wrap up** ends a conversation with a summary: its numbers (turns, corrections, average clarity
and pace) and a short review written by the LLM from the whole conversation and its corrections,
in your own language. It is saved with the conversation, and a conversation that was not
wrapped up can be summarized later from the History page. Saying more after a summary drops it,
so it can be written again for the whole conversation.

### Sentence patterns
The Patterns page lists 100 sentence patterns for each language by CEFR level (A1 to C2), such
as "I'd like …", "should have + past participle", or "Never have I …" in English, and "Ich
möchte + noun / + infinitive" or "hätte + infinitive + sollen" in German. There is no official
level for a pattern;
each is placed where the grammar it needs is usually taught. Picking one starts a round: the LLM
writes five new sentences that need the pattern, in your own language, each with a model
answer in the language you practise. You say each sentence in that language; the recording is transcribed locally and
the LLM judges it by its meaning, its grammar, and whether the pattern was used, not by whether
it matches the model answer. You can try again, hear the right sentence, or ask for the answer.
A round's score counts the sentences that were right at the first try and is kept with the
pattern; the sentences themselves are not stored. When your own language is the language you practise, a
short instruction ("Say that you regret …") is shown in place of a sentence to translate.

### Videos
The Videos page takes a link to a YouTube video that has subtitles in the language you practise. The video is played
by YouTube's own embedded player, inside the app, and is never downloaded. The app reads the
video's subtitles (preferring ones written by a person to automatic ones) and its title, and
saves them in the local database, cut into sentences: a subtitle line breaks where it fits the
screen, so the lines are joined and cut again at the sentence ends, and each sentence gets the
seconds between which it is said. Clicking a sentence plays just that part; it can be repeated,
slowed down, and listened to with the text hidden. With "Play on" turned on, playing does not
stop at the end of the sentence but goes on to the end of the video, and the sentence being
said is marked as it goes. The subtitles YouTube draws over the video are kept off, since the
sentences are read in the list under it.

**Levels.** When a video is added, the LLM estimates the CEFR level (A1 to C2) a learner needs
to follow it, from sentences taken from its start, middle, and end and from how fast it is
spoken; the whole text is not sent. The Videos page shows the level on each video and lists
one level at a time. On a video's page the level can be changed by hand or estimated again.
Without a configured model a video is saved without a level.

**Shadowing.** "Say it after" stops the video and records you saying the sentence you just
heard. The recording is transcribed locally and compared with the sentence word by word (no
LLM): the page shows the share of words that came through and marks the ones that did not.
Punctuation and capitals are ignored, and spellings that sound the same are equal: in English
"I've" equals "I have" and "three" equals "3"; in German "geht's" equals "geht es", "ß" equals
"ss", and "drei" equals "3"; in Korean "셋" equals "3"; in Russian "ё" equals "е" and "три" equals "3"; in Spanish an accent that only tells apart words that sound the same is not heard ("tú" equals "tu", "sí" equals "si"), while one that marks a stress is ("hablo" is not "habló"), as are "ñ" and "ü" ("año" is not "ano"); "¿" and "¡" are ignored like other punctuation, and "tres" equals "3". Speech recognition often leaves out or adds
the spaces of Korean ("할수 있어요" for "할 수 있어요"), so Korean is compared by its letters,
wherever the spaces fall; this holds for the corrections and the pattern answers too, and the LLM's
correction of spaces alone is dropped. Each
sentence keeps its best score. A sentence not said in full goes to the Corrections page, with
the words that were not heard and what was heard in their place ("gaps" heard as "guess"). Every
try, right or not, is also logged with the sentence and what was heard, so the words you are
often not heard saying can be looked into later.

**Translation.** "Translation" on a video's page shows each sentence in your feedback
language under the original. The first time it is turned on for a video, all of the video's
sentences are sent to the LLM, a few dozen at a time, and translated; the translations are kept
in the local database, so the video opens with them afterwards without asking the LLM again.
Sentences a request failed on, or that the LLM left out, are asked for once more right away;
any still without a translation are counted on the page, with "Try again" to ask for just those.
Each language of yours is translated on its own. When your own language is the language you practise there is
nothing to translate into. A translation follows the sentences as they are cut, so a sentence
cut short by subtitles is translated as it stands.

**Export.** "Export the text" on a video's page saves its sentences as Markdown or prints them,
with the title, the link, the channel, and the level on top; the times and the translation can be
left out. The desktop app also saves them as a PDF (A4); in a browser, choose PDF in the print
dialog. The translation can be included once it is on the page: exporting never sends anything
to the LLM.

**Search.** The search box on the Videos page looks for a word or phrase in the subtitles of
all videos saved for the language you practise, ignoring capitals (of umlauts too); a result opens its video at that sentence, so you can hear how the phrase is
used elsewhere.

**Your own patterns.** "Make a pattern" shows the chosen sentence word by word; click the
first and the last word of the expression you want. The LLM turns it into a formula such as
"the closest I've ever gotten to + noun/-ing" with a note on its use, and it is saved under
"Yours" on the Patterns page with the sentence as its example. It is practised like any other
pattern, links back to its place in the video, and stays when the video is deleted. Only the
sentence and the marked part are sent to the LLM.

**Similar videos.** "Find similar videos" on a video's page has the LLM think of two or three
YouTube searches from the video's title and a part of its subtitles. YouTube is searched with
[yt-dlp](https://github.com/yt-dlp/yt-dlp), and the first few videos found (Shorts and videos
over an hour left out) are checked: their subtitles are read and their level estimated,
as when a video is added. Only those one level apart at most from the video's own are
suggested, nearest first; "Add" saves one and opens it. Nothing is saved until you add it. A
search asks the LLM up to seven times and takes about ten seconds.

- The subtitles are read, and YouTube is searched, the way YouTube's own page does it, not
  through an official interface, so this can stop working when YouTube changes something. A video whose owner does
  not allow embedding cannot be played.
- Subtitles are kept on this computer (in the Android app, on the phone); deleting a video deletes them, but not the words saved from it or its sentences on
  the Corrections page (left without a link to the video) or the log of your tries at saying
  them after it. Besides the parts sent to
  estimate a level, all of them are sent to the LLM when they have no punctuation (below) and when
  their translation is turned on.
- **Automatic subtitles.** YouTube's automatic subtitles sometimes have no punctuation, so they
  cannot be cut at sentence ends. When a video is added with such subtitles, the LLM adds the
  punctuation and the capitals, up to 300 words a request, four requests at a time. Only the
  marks and the capitals are taken from its reply: every word stays as YouTube wrote it, even
  where the LLM "corrected" a recognition error, and keeps its time. A part whose reply is too
  unlike the words (fewer than nine in ten found in it), and the whole video when no model is set
  up, is kept line by line as YouTube shows it.

### Practising corrections
The Corrections page lists the fixes from all saved conversations, the sentences you got
wrong in pattern practice (with the sentence that was asked for), and the sentences of a video
you did not say in full after it (with the words that were not heard, linked to the sentence).
They are under two tabs: **Expressions**, the better sentences from conversations and patterns,
and **Shadowing**, the sentences of videos. "Say it" records you, the
recording is transcribed locally like any other line, and the words are compared with the better
sentence: punctuation and capitals are ignored, short forms equal their words ("I'm" and "I am",
"geht's" and "geht es"), and the sentence may be part of something longer. A match is counted ("Said right ×2"); otherwise the page shows what was heard
and which words were missing. Speech recognition mishears too, so a try can be counted by hand.
No LLM is used for this. A correction can be removed from the list; one from a conversation
stays in that conversation. Deleting a conversation removes its corrections. In pattern
practice, a new wrong try at the same sentence replaces the earlier one, and an answer that was
only shown, not tried, is not kept. In shadowing, likewise, a new try at the same sentence that
is not in full replaces the earlier one.

### Speech-to-text
What you say is transcribed locally with [Whisper](https://github.com/SYSTRAN/faster-whisper): no
API key is needed and the audio never leaves your machine. English is heard by the English-only
`small.en` model and every other language by the multilingual `small` model (~480 MB each), told
which language is spoken. A model is downloaded into the data folder (`whisper/`) in the
background the first time its language is practised, with its progress shown at the top of the
page; a recording made before it is there waits for it. Set the `WHISPER_MODEL` environment
variable to use another one (an English-only `.en` model set there is used for English alone). Because it is spoken, punctuation and capitals are
never corrected. The clarity score is Whisper's confidence in the words it heard, a proxy for how
clearly they were pronounced. Allow microphone access when asked.

### Text-to-speech
Your partner's lines are read aloud with a local voice of the language you practise: English by
[Kokoro](https://github.com/thewh1teagle/kokoro-onnx) (~350 MB for all its voices); German,
Russian, and Spanish by [Piper](https://github.com/OHF-Voice/piper1-gpl) with a voice
from [Piper's voices](https://huggingface.co/rhasspy/piper-voices) (`de_DE-thorsten-high`,
~114 MB; `ru_RU-irina-medium`, ~63 MB; `es_MX-claude-high`, ~63 MB), since Kokoro has no German
or Russian voice and reads Spanish less well; and Korean, for which neither has one, by
[Supertonic 3](https://huggingface.co/supertone-oss-archive/supertonic-3) (~400 MB for all its
voices). Supertonic's makers stopped working on it in 2026 and keep it in an archive, from which
the app downloads a fixed version. The files are downloaded in the background the first time the language is practised,
and rendered clips are cached in `backend/data/tts/cache/`.

**Choosing the voice.** Under Settings, "Partner's voice" offers the voices of the language you
practise, and each language keeps its own choice. "Hear it" plays a sample.

- English: Kokoro's most natural voices: Heart (the default), Bella, Nicole, and Sarah (American,
  female), Michael, Fenrir, and Puck (American, male), Emma and Isabella (British, female), and
  George and Fable (British, male). British voices speak with British pronunciation. All of them
  are in the same files, so choosing another downloads nothing more.
- German: the Piper voices that have one speaker: Thorsten (male, the default and the only one in
  high quality), Kerstin and Ramona (female), Eva (female, in the lowest quality), and Karlsson
  and Pavoque (male). A voice is downloaded the first time it is chosen (21 to 114 MB), with its
  progress shown under the navigation bar.
- Korean: Supertonic's ten voices, F1 to F5 (female; F1 is the default) and M1 to M5 (male).
  They share one model, so choosing another downloads only its style file (~290 KB).
- Russian: Piper's four Russian voices, all in medium quality: Irina (female, the default), and
  Denis, Dmitri, and Ruslan (male). Each is downloaded the first time it is chosen (~63 MB).
- Spanish: Piper's Spanish voices with one speaker: Claude (from Mexico, female, the default) and
  Daniela (from Argentina, female), both in high quality; Davefx (from Spain, male) and Ald (from
  Mexico, male), in medium quality; and Carlfm (from Spain, male, in the lowest quality). Each
  speaks with the accent of its country, and is downloaded the first time it is chosen (28 to
  114 MB).

Downloaded voices stay in `tts/`. Without a choice, the `TTS_VOICE` environment variable names
the voice, which may be any voice of the same kind (Kokoro for English, Piper for German, Russian, and Spanish, Supertonic for Korean); a
choice made under Settings comes first. While a download is running, or if the backend cannot
produce audio, the browser's built-in voice for the language is used instead.

## Run from source
You need [uv](https://docs.astral.sh/uv/) and Node.js. Run the backend and frontend in separate
terminals, then open http://localhost:5173.

```bash
# Backend (http://127.0.0.1:8000)
cd backend
uv run uvicorn app.main:app --reload

# Frontend (http://localhost:5173)
cd frontend
npm install
npm run dev
```

To set the model and API key from a file instead of the Settings page (handy with a fresh data
folder, or for trying another provider), copy `backend/.env.example` to `backend/.env`, fill it
in, and start the backend with `uv run --env-file .env uvicorn app.main:app --reload`. `.env` is
git-ignored; a model saved on the Settings page takes priority over it. (LiteLLM also loads
`backend/.env` by itself when the backend is started in `backend/`.)

### Desktop app
The desktop app is an Electron window that starts and stops the backend for you.

```bash
cd desktop
npm install
npm run dev    # run from this checkout, using backend/data
npm run dist   # build desktop/release/SOS My Language-<version>-arm64.dmg
```

`npm run dist` first downloads the uv release pinned in `desktop/scripts/fetch-uv.mjs` (checked
against its SHA-256) into `desktop/vendor/`, to bundle it into the app, so the built app needs
nothing else installed. Releases are built and published by GitHub Actions when a version tag is
pushed; see [docs/git-workflow/versioning.md](docs/git-workflow/versioning.md).

The packaged app keeps its files in `~/Library/Application Support/SOS My Language/`; see
[Where files are kept, and uninstalling](#where-files-are-kept-and-uninstalling).

### Android app
The Android app needs the Android SDK (platform 36), Java 17 or later, and Python of the version in
`backend/.python-version`. Build the frontend first.

```bash
npm --prefix frontend run build
cd android
./gradlew assembleDebug       # app/build/outputs/apk/debug/app-debug.apk
./gradlew testDebugUnitTest   # unit tests
```

It is built for 64-bit ARM; add `-Pabi=x86_64` for an emulator on an Intel computer.

## Tests
```bash
cd backend && uv run pytest     # API and logic, against a temporary data folder
cd frontend && npm test         # unit tests (Vitest)
cd desktop && npm test          # unit tests (Vitest)
```

The backend tests never call a real LLM, Whisper, Kokoro, Piper, or Supertonic, and never reach the network. The
exception is a dozen "live" tests that send real requests to a model and check the shape of its
replies; they run only when asked for, with a key in `backend/.env`:

```bash
cd backend && uv run --env-file .env pytest -m live
```

Opening a pull request into `main`, and every later push to it, runs all three suites, the live tests (with a key kept as the
repository secret `GEMINI_API_KEY`; without it they skip themselves), the frontend build, and the
desktop type check (`.github/workflows/ci.yml`).

## Adding a language
Everything that differs from one language to the next is in one place,
`backend/app/languages/`: a package for each language (`english/`, `german/`, `korean/`, `russian/`, `spanish/`) that defines a
`Language` (see `base.py` for what each field means).

1. Copy one of the packages and fill it in: the language's code and names, its Whisper model and
   subtitle codes, its abbreviations, how short forms and number words are heard
   (`spell_out`, `numbers`), its voices (Kokoro, Piper, or Supertonic), the opening line of each built-in topic
   (`openers.py`), its sentence patterns by level (`patterns.py`), and the examples its prompts use.
2. List it in `backend/app/languages/__init__.py`.
3. Run `cd backend && uv run pytest`: `tests/test_languages.py` checks every listed language for
   what is missing (an opening line for each topic, patterns at every level, voices, ...).

Nothing else changes: the first start, the selector, and Settings offer whatever is listed, and
each row in the database says which language it belongs to (the `target` column), so a new
language starts empty next to the others.

## Adding a language for the pages
The texts of the pages are in `frontend/src/i18n/`: `en.ts` has every text by a key, a file for
each other language (`ko.ts`, `ja.ts`, `zh-Hans.ts`, ...) the same keys in that language, and
`content.<language>.json` the built-in topics, categories, pattern notes, and voice descriptions
by their English text (the backend keeps those in English). Every language of `LANGUAGES` in
`frontend/src/stores/settings.ts` has both files.

1. Copy `ko.ts` and `content.ko.json` to files for the new language and translate the values.
   `{name}` is filled in and must be kept; a text may be written as `one | many` where the
   language tells them apart, and is worded to fit any number where it has more forms than two
   ("Sentences: {n}"). `{language}` is filled with the language's name as `lang.*` has it, so
   word the sentence to take that one form.
2. Add the language to `LANGUAGES` of `frontend/src/stores/settings.ts` if it is not there, and
   list both files in `frontend/src/i18n/index.ts` under that name (for example `Japanese`).
3. Run the tests. TypeScript refuses a file that lacks a key; `frontend/src/i18n/files.test.ts`
   checks each file for the names to fill in and `index.test.ts` that every language of
   `LANGUAGES` has its pages; `backend/tests/test_page_texts.py` checks that every built-in
   text of the backend has its entry in each `content.<language>.json`.

A page must not contain a fixed text: use `t('key')` for a text of the pages and `tc(text)` for a
built-in text that comes from the backend.

## Structure
- `backend/` — FastAPI app; `app/languages/` holds what is specific to each language taught. Everything it stores lives in `backend/data/` (git-ignored): the SQLite file `app.db` (topics, conversations, and settings, for every language), the `whisper/` speech-recognition models, and the `tts/` voices and cache.
- `frontend/` — Vue 3 app; `src/i18n/` holds the texts of the pages in each language they are written in; `/api` requests are proxied to the backend by Vite. Once built (`npm run build`), the backend serves it too, so http://127.0.0.1:8000 alone runs the whole app.
- `desktop/` — Electron shell that starts the backend and shows the app in a window.
- `android/` — Android app (Kotlin): a WebView shows the built frontend, and Python in the app (Chaquopy) runs the backend's routes through `backend/app/bridge.py`, without FastAPI and without a port. The packages it adds are installed from PyPI by the build, in the versions of `backend/uv.lock`.

Built with FastAPI and SQLite (backend), Vue 3, TypeScript, Vite, Pinia, and Tailwind CSS + daisyUI
(frontend), and Electron (desktop).

## License
[MIT](LICENSE). Piper (GPL-3.0) and its voices are not part of this repository or the installer:
they are downloaded on the first launch, like the other Python packages. Nor is the Supertonic
model (OpenRAIL-M), which is downloaded the first time Korean is practised. Third-party work shipped in the built app — the libraries and the heading font, Bricolage
Grotesque (SIL Open Font License 1.1) — is credited in
[frontend/public/THIRD_PARTY_NOTICES.txt](frontend/public/THIRD_PARTY_NOTICES.txt), which is also served by the app at
`/THIRD_PARTY_NOTICES.txt`.
