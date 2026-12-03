#!/usr/bin/env python3
"""Detect whisper repetition loops in an SRT.

Whisper sometimes locks onto one caption and emits it over and over, silently
replacing minutes of real speech. Real speech almost never repeats the
same caption verbatim LOOP_MIN times back to back, so a run that long is
treated as a loop.

Usage: loopcheck.py <file.srt> [offset_seconds]
Prints one line per loop (times shifted by offset_seconds). Exits 0 if clean, 1 if a
loop was found, 2 if the file couldn't be read.
"""

import os
import sys

from stitch import parse_chunk, to_stamp

LOOP_MIN = int(os.environ.get("LOOP_MIN", "5"))


def find_loops(segments):
    """Yield (start_ms, end_ms, count, text) for each run of >= LOOP_MIN identical captions."""
    run = []
    for segment in list(segments) + [None]:
        if segment and run and segment[2].strip().lower() == run[0][2].strip().lower():
            run.append(segment)
            continue
        if len(run) >= LOOP_MIN:
            yield run[0][0], run[-1][1], len(run), run[0][2]
        run = [segment] if segment else []


def main():
    path = sys.argv[1]
    offset_ms = int(float(sys.argv[2]) * 1000) if len(sys.argv) > 2 else 0

    try:
        loops = list(find_loops(parse_chunk(path, offset_ms)))
    except (OSError, ValueError) as e:
        print(f"   couldn't read {path}: {e}", file=sys.stderr)
        sys.exit(2)
    for start, end, count, text in loops:
        print(f"   loop {to_stamp(start)[:8]}-{to_stamp(end)[:8]}  x{count}  \"{text[:60]}\"")
    sys.exit(1 if loops else 0)


if __name__ == "__main__":
    main()
