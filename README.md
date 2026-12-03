# audiostrip: any video's audio and transcript, free and private

Paste a YouTube link into Claude Code and say "rip the audio", or "transcribe this". You get an MP3, and if you want
it, a timestamped transcript and subtitles. It all runs on your own machine: no API keys, no uploads, no per-minute
fees.

Made for turning long video (courses, webinars, recorded calls, podcasts) into something you can search and quote.

- **Built for long files:** audio is split into 20-minute chunks transcribed in parallel, as many at once as your
  machine's memory allows.
- **Catches whisper's loops:** whisper sometimes repeats one sentence for minutes, silently replacing real speech.
  Every chunk is checked, and a looping one is redone.
- **Knows how to recover:** when YouTube blocks a download, the skill follows a short ladder of fixes instead of
  guessing.

Built by Jason Cumbers.

## Install

Requires [Claude Code](https://claude.com/claude-code). macOS or Linux.

```bash
git clone https://github.com/jasoncumbers/claude-audiostrip.git
cd claude-audiostrip
./install.sh
```

This copies one folder: `~/.claude/skills/audiostrip/` (or into `$CLAUDE_CONFIG_DIR` if you set it).

Then the tools it uses. On macOS:

```bash
brew install yt-dlp ffmpeg whisper-cpp
~/.claude/skills/audiostrip/bin/setup --download   # the transcription model, ~3 GB, only needed for transcripts
```

On Linux: install `ffmpeg` from your package manager, the current `yt-dlp` from its own releases (distro copies are
often too old for YouTube) plus a JavaScript runtime it needs, and build [whisper.cpp](https://github.com/ggml-org/whisper.cpp),
then put its `whisper-cli` (in `build/bin/`) on your PATH. You can also ask Claude to set it up; it will ask before
installing anything.

## Use

In a new Claude Code session:

```
rip the audio from https://youtu.be/VIDEO_ID
transcribe https://youtu.be/VIDEO_ID and call it "Pricing Workshop"
transcribe ~/Downloads/call-recording.m4a
```

Or run the tools yourself: see [`skill/audiostrip/README.md`](skill/audiostrip/README.md) for every flag, the chunking
tradeoff, and the 403 recovery ladder.

Only download what you have the right to keep.

## Uninstall

```bash
./uninstall.sh
```

The transcription model stays in `~/.cache/audiostrip/`; delete that folder too if you want the space back.

## License

MIT. See [LICENSE](LICENSE).
