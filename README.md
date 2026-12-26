# SilenceCut Plan

A lightweight command-line tool that converts FFmpeg silence detection logs into a non-destructive edit decision plan for podcast, tutorial, and short-form video workflows. It emits source/output millisecond ranges as JSON or CSV. It does not render, delete, or change your media.

## Usage

Python 3.10+; no Python dependencies. FFmpeg is optional if you already have a log. Generate a global (not per-channel) silence log, choose an appropriate noise threshold, and obtain the precise source duration:

```sh
ffmpeg -i input.mp4 -af silencedetect=noise=-35dB:d=0.4 -f null - 2> silence.log
ffprobe -v error -show_entries format=duration -of default=noprint_wrappers=1:nokey=1 input.mp4
python silencecut.py silence.log --duration 120.5 --padding 0.15 --min-cut 0.25
python silencecut.py silence.log --duration 120.5 --format csv > timeline.csv
```

Replace 120.5 with your actual media duration in seconds. Use a log generated from the same source/time range. The default keeps 150 ms next to speech and removes only cuts at least 250 ms long after padding. Check the proposed edits before applying them in an editor. A wholly silent input may produce no keep ranges.

JSON's schema_version is 1; cuts are source-only ranges; keeps map source ranges to the compacted output timeline. All ranges are half-open and in milliseconds. CSV outputs keep ranges. Exit code 2 means invalid input or unreadable file.

## Tests

```sh
python -m unittest discover -v
```

Initial prototype. Known limits: timing accuracy depends on the log and supplied duration; no rendering or direct NLE integration is provided; per-channel detection is rejected. Created with AI-assisted development; review all proposed changes. No external usage claims are made.

MIT licensed. Contributions should include reproducible test cases without private media or logs.
