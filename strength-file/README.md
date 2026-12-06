# The Strength File — Desk Dog pipeline

Desk Dog episodes are short 1080×1920 webtoon Reels. Bots write the script and captions, generate the panel illustrations, composite the video, and queue the finished post in Buffer for Instagram and Threads. This folder is the compositing side of that pipeline, plus a few stills.

## Layout

```
strength-file/
  tools/
    webtoon_fun.py   Reel builder: Ken Burns, captions, bubbles, punch-in cuts, SFX, music
    contact.py       10-frame contact sheet from a finished MP4, with duration and loudness
    cfgbase.py       Shared colors and Ken Burns helpers used by per-episode configs
    sfx/             Short comic sound effects (boing, bonk, ding, gulp, pop, sad, whoosh)
  samples/
    desk-dog-s2-overview.png
    contact-sheet-B01-8-glass-panic.png
    contact-sheet-B06-green-break.png
```

Each episode lives in its own folder (`ep13`, `B01`, and so on) with:

1. Panel images, usually under `_build/`.
2. A `cfg.py` that lists the panels, scene timings, on-screen copy, camera moves, and SFX cues. It imports `cfgbase`.
3. The rendered `desk-dog-*.mp4` (not included here).

## How a Reel is built

```text
panels + cfg.py  →  webtoon_fun.py  →  MP4  →  contact.py  →  contact sheet
                         ↓
              captions drafted by the bots
                         ↓
              queued in Buffer after I approve them
```

```bash
# from an episode workspace, with STRENGTH_FILE_ROOT pointing at the parent of ep01, ep02, ...
python3 tools/webtoon_fun.py ep13          # render the Reel
python3 tools/webtoon_fun.py ep13 0 30 60  # preview selected frames as PNGs
python3 tools/contact.py ep13              # contact sheet
```

## Setup

- Python 3 with [Pillow](https://python-pillow.org/)
- [ffmpeg](https://ffmpeg.org/) and ffprobe, for encoding, loudness, and frame grabs
- Fonts: Poppins, Bangers, and Comic Neue for the Reels; DejaVu Sans for contact-sheet labels

Environment variables, all optional:

| Variable | What it points to | Default |
|---|---|---|
| `STRENGTH_FILE_ROOT` | Parent folder of the episode directories | parent of `tools/` |
| `STRENGTH_FILE_FONT_DIR` | Google-fonts style directory with `Poppins/`, `Bangers/`, `Comic Neue/` | `/usr/share/fonts/truetype/sand-box/google/` |
| `STRENGTH_FILE_SFX_DIR` | Short wav files | `tools/sfx/` |
| `STRENGTH_FILE_MUSIC_DIR` | Background music used by episode configs | `strength-file/music/` |
| `STRENGTH_FILE_CONTACT_FONT_BOLD` / `STRENGTH_FILE_CONTACT_FONT` | Contact-sheet label fonts | DejaVu Sans on the system |

Background music is not in this repo. Point `STRENGTH_FILE_MUSIC_DIR` at your own files, and set the path in each episode's `cfg.py` the same way the existing configs do.

## Samples

The overview is eight episodes from the Gym Arc (Desk Dog season 2). The two contact sheets are office-arc episodes: one on the "eight glasses of water a day" claim, and one on a 40-second green-view break. Videos are left out on purpose; these stills are enough to see the format.
