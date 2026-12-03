# audiostrip: tool notes

## Commands

```bash
bin/setup                                   # check tools and the model
bin/setup --download                        # also download the whisper large-v3 model (~3 GB)
bin/audiostrip "<url>"                      # rip audio to ~/Downloads as MP3
bin/audiostrip "<url>" -o <dir> -n "<name>" --transcribe
bin/transcribe <file> [output.txt] [model.bin]
```

| Flag | Default | Notes |
|---|---|---|
| `-o, --out` | `~/Downloads` | Output folder |
| `-n, --name` | the video's title | Base name for the MP3 and the transcript |
| `-t, --transcribe` | off | Transcribe after the rip |

Environment: `WHISPER_MODEL` (model path), `CHUNK_SECS` (1200), `JOBS` (one per 16 GB of memory, 1 to 4), `THREADS`
(4), `YTDLP_CLIENTS` (`mweb,web`), `LOOP_MIN` (5).

Transcription writes two files: a `.txt` with one `[HH:MM:SS] text` line per segment (for reading and searching), and
an `.srt` (subtitles, for scrubbing alongside the video). The model is looked for at `$WHISPER_MODEL`, then
`~/.cache/audiostrip/ggml-large-v3.bin`.

## Why it chunks

One whisper pass over a 6-hour file is a long serial job that leaves most of the machine idle. `bin/transcribe` splits
the audio into 20-minute chunks, runs several workers at once, then shifts each chunk's timestamps by its place in the
original and merges them. Each worker loads its own copy of the model (3-4 GB), so the number of workers defaults to
one per 16 GB of memory, from 1 to 4. Set `JOBS` yourself to go faster or lighter.

The tradeoff: chunks are cut at fixed times, not at silences, so a word can land on a seam. That's fine for search and
reference, not for exact quotes.

## Repetition loops

Whisper sometimes locks onto one caption and repeats it for minutes, silently replacing real speech. After the first
pass, every chunk is checked (`lib/loopcheck.py`: the same caption 5+ times in a row is a loop). A looping chunk is
transcribed again with `-mc 0`, which drops the carried-over context that feeds the loop. Clean chunks keep their
first pass. If a loop survives the retry, the run still finishes and ends with a warning naming the stretch. Check any
transcript: `python3 lib/loopcheck.py <file.srt>`.

## The 403 ladder

YouTube rotates which player clients get real media, so a rip that worked last month can start failing. The error
tells you which rung to try. Change one thing at a time.

| Symptom | Meaning | Next rung |
|---|---|---|
| `HTTP Error 403: Forbidden` after "Downloading 1 format(s)" | the client got a URL it isn't allowed to fetch | `YTDLP_CLIENTS=mweb,web` (the default) |
| `Requested format is not available` / `only images are available` | every client was blocked | add `--cookies-from-browser <your browser>` to the yt-dlp line in `bin/audiostrip` |
| `ios client ... requires a GVS PO Token` | the ios client is a dead end for now | leave `ios` out of `YTDLP_CLIENTS` |
| a DRM warning on the `tv` client | expected | leave `tv` out of `YTDLP_CLIENTS` |

For the cookies rung, edit the `yt-dlp` line in `bin/audiostrip` (in the installed skill folder) and add the flag.

First, update yt-dlp (`brew upgrade yt-dlp` or `pip install -U yt-dlp`): most breakages are fixed upstream within days.
Current yt-dlp versions also need a JavaScript runtime for YouTube (Homebrew installs `deno` with it; elsewhere see
yt-dlp's install notes).

`mweb`/`web` often fetch a combined audio+video format, so the download is bigger than the MP3. That's fine: the video
is thrown away and the audio is still far above what transcription needs.
