---
name: audiostrip
description: Rip the audio from a YouTube (or any yt-dlp-supported) URL to an MP3, and optionally transcribe it locally with whisper.cpp into a timestamped .txt and an .srt. Free and private, with no API keys and no upload. Long files are split into chunks and transcribed in parallel, and whisper's repetition loops are caught and redone. Use when the user says "rip the audio", "get me the MP3", "audiostrip <url>", "transcribe this video", "turn this webinar/course/podcast into text", or pastes a video URL and asks for its audio or transcript.
---

# audiostrip

The tools live next to this file: `bin/audiostrip`, `bin/transcribe`, `bin/setup`. This skill runs them; it doesn't
reimplement them. Below, `<skill>` means this skill's folder (normally `~/.claude/skills/audiostrip`).

## 1. What the user wants

- **A URL only:** rip the audio to `~/Downloads`.
- **A URL and a folder:** rip there (`-o <folder>`).
- **"transcribe", "transcript", "text":** add `--transcribe`.
- **A name for the files** ("call it X"): pass `-n "X"` so the MP3 and the transcript share it. Otherwise the video's
  title is used.
- **A file they already have:** `bin/transcribe <file> [output.txt]`.

No URL yet: ask for it. Timestamp parts of the URL (`?t=`, `&t=`) are stripped by the script.

## 2. First run on this machine

Run `<skill>/bin/setup`. It lists what's missing (yt-dlp, ffmpeg, whisper-cli, python3) and whether the whisper model
is there. Only yt-dlp and ffmpeg are needed to rip; whisper-cli and the model are only for transcripts.
**The model is a ~3 GB download** (`bin/setup --download`): tell the user the size and get their OK before running it.
Installing missing tools (`brew install yt-dlp ffmpeg whisper-cpp` on macOS) also needs their OK.

## 3. Run it

```bash
<skill>/bin/audiostrip "<url>" -o "<folder>" -n "<name>" [--transcribe]
```

- Give the command a long timeout (10 minutes or more) for anything over an hour. A short timeout kills a long
  download partway through.
- Transcribing a long file takes real time, even in parallel. Run it in the background if you can and do other work
  meanwhile.
- Speed and load knobs (environment variables): `CHUNK_SECS` (default 1200), `JOBS` (parallel workers; default one
  per 16 GB of memory, 1 to 4; each loads the 3-4 GB model), `THREADS` (per worker, default 4). Lower `JOBS` to keep
  the machine responsive.

## 4. When the rip fails

It's almost always YouTube changing which player clients get real media. **Read the error and pick the matching rung
from the 403 ladder in `<skill>/README.md`.** Don't try flags at random; change one thing at a time
(`YTDLP_CLIENTS=...` overrides the client list). If it still fails past the last rung, show the user the full error.

## 5. Report

One line for the rip: the MP3's full path and its size. If transcribed, add the `.txt` and `.srt` paths and how long
the recording is. If the run printed a repetition-loop warning, say which stretch is affected: those minutes are
missing real speech.

**Don't paste the transcript into the chat.** It's a file. Summarize it only if asked.

## Limits worth knowing

- Chunks are cut at fixed times, not at silences, so a word can be split at a seam (about one seam per 20 minutes).
  Fine for search and reference; for exact quotes, check the seams or transcribe with a larger `CHUNK_SECS`.
- Respect copyright and the site's terms: rip only what the user has the right to keep.
