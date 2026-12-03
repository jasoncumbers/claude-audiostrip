#!/usr/bin/env python3
"""Merge per-chunk whisper SRTs back into one transcript.

Each chunk was transcribed in isolation, so every chunk's timestamps restart at
00:00:00. Chunk N therefore has to be shifted forward by N * chunk_seconds
before the pieces mean anything as a whole.

Writes two files:
  <out>.txt  — one "[HH:MM:SS] text" line per segment, for reading
  <out>.srt  — standard subtitles, for scrubbing alongside the video
"""

import glob
import os
import re
import sys

TIME = re.compile(r"(\d{2}:\d{2}:\d{2},\d{3}) --> (\d{2}:\d{2}:\d{2},\d{3})")


def to_ms(stamp):
    hours, minutes, rest = stamp.split(":")
    seconds, millis = rest.split(",")
    return ((int(hours) * 60 + int(minutes)) * 60 + int(seconds)) * 1000 + int(millis)


def to_stamp(ms):
    ms = max(0, ms)
    hours, ms = divmod(ms, 3600000)
    minutes, ms = divmod(ms, 60000)
    seconds, ms = divmod(ms, 1000)
    return f"{hours:02d}:{minutes:02d}:{seconds:02d},{ms:03d}"


def parse_chunk(path, offset_ms):
    with open(path, encoding="utf-8", errors="replace") as handle:
        raw = handle.read().strip()

    for block in raw.split("\n\n"):
        if not block.strip():
            continue
        match = TIME.search(block)
        if not match:
            continue
        # Line 0 is the index, line 1 the timing, the rest is the caption.
        text = " ".join(line.strip() for line in block.split("\n")[2:]).strip()
        if not text:
            continue
        yield to_ms(match.group(1)) + offset_ms, to_ms(match.group(2)) + offset_ms, text


def main():
    work_dir, out_txt, chunk_seconds = sys.argv[1], sys.argv[2], int(sys.argv[3])
    stem, ext = os.path.splitext(out_txt)
    out_srt = (stem if ext.lower() in (".txt", ".srt") else out_txt) + ".srt"
    if ext.lower() == ".srt":
        out_txt = stem + ".txt"

    srt_blocks, txt_lines, index = [], [], 1

    chunks = sorted(glob.glob(os.path.join(work_dir, "part_*.wav.srt")))
    if not chunks:
        sys.exit("No chunk transcripts found — every whisper worker failed.")

    for path in chunks:
        # The chunk's own number sets its offset, so a chunk that failed doesn't shift every later one.
        number = int(re.search(r"part_(\d+)\.wav\.srt$", path).group(1))
        offset = number * chunk_seconds * 1000
        for start, end, text in parse_chunk(path, offset):
            srt_blocks.append(f"{index}\n{to_stamp(start)} --> {to_stamp(end)}\n{text}\n")
            txt_lines.append(f"[{to_stamp(start)[:8]}] {text}")
            index += 1

    with open(out_srt, "w", encoding="utf-8") as handle:
        handle.write("\n".join(srt_blocks))
    with open(out_txt, "w", encoding="utf-8") as handle:
        handle.write("\n".join(txt_lines) + "\n")

    print(f"   {index - 1} segments from {len(chunks)} chunks")


if __name__ == "__main__":
    main()
