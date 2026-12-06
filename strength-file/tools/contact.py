"""Build a 10-frame contact sheet from a finished Desk Dog Reel.

Usage:
    python3 contact.py ep01

Looks for desk-dog-*.mp4 inside STRENGTH_FILE_ROOT/<episode>/ and writes
contact-sheet.png next to it.
"""
import sys, subprocess, re, os, glob, tempfile
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

SERIES_ROOT = Path(os.environ.get("STRENGTH_FILE_ROOT", Path(__file__).resolve().parent.parent)).resolve()
FONT_BOLD = os.environ.get("STRENGTH_FILE_CONTACT_FONT_BOLD", "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf")
FONT_REG = os.environ.get("STRENGTH_FILE_CONTACT_FONT", "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf")

ep = sys.argv[1]
episode_dir = SERIES_ROOT / ep
mp4 = [f for f in glob.glob(str(episode_dir / "desk-dog-*.mp4"))][0]
d = float(subprocess.run(
    ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", mp4],
    capture_output=True, text=True,
).stdout)
r = subprocess.run(
    ["ffmpeg", "-nostats", "-i", mp4, "-af", "ebur128=framelog=quiet", "-f", "null", "-"],
    capture_output=True, text=True,
).stderr
I = float(re.findall(r"I:\s+(-?[0-9.]+) LUFS", r)[-1])
ts = [round(d * k / 10 + 0.1, 1) for k in range(10)]
W, H = 324, 576
sheet = Image.new("RGB", (5 * W + 60, 2 * H + 130), (24, 24, 24))
dr = ImageDraw.Draw(sheet)
f = ImageFont.truetype(FONT_BOLD, 28)
fs = ImageFont.truetype(FONT_REG, 20)
dr.text((30, 20), f"{Path(mp4).name}  ·  {d:.1f} s  ·  {I:.1f} LUFS", font=f, fill="white")
with tempfile.TemporaryDirectory() as tmpdir:
    for i, t in enumerate(ts):
        tmp = str(Path(tmpdir) / f"cs_{i}.png")
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", str(t), "-i", mp4, "-frames:v", "1", tmp], check=True)
        im = Image.open(tmp).resize((W, H))
        x = 30 + (i % 5) * W
        y = 80 + (i // 5) * (H + 20)
        sheet.paste(im, (x, y))
        dr.text((x + 6, y + 4), f"{t:.1f}s", font=fs, fill=(255, 205, 40))
out = episode_dir / "contact-sheet.png"
sheet.save(out)
print(ep, round(d, 2), I, "->", out)
