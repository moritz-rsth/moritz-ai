"""Compress deck media once: originals in raw/, slide-ready copies in assets/.

    python media.py <raw-dir> <assets-dir> [--force] [--keep-audio]
                    [--video-width 640] [--crf 30] [--image-width 1600] [--max-seconds 10]

Every file in <raw-dir> gets a compressed copy in <assets-dir>, and only when
the copy is missing or older than its original, so rerunning after adding or
replacing one clip touches only that clip. Each re-encode loses quality and
takes time; never compress a file in assets/ again, compress its original.

- Video (.mp4 .mov .m4v .webm .mkv .avi) → <name>.mp4, H.264 at --crf, scaled
  to --video-width, audio dropped (deck clips play muted), plus <name>-poster.jpg
  from the first frame for the <video poster="{{...}}"> attribute.
- Photos (.jpg .jpeg .heic .webp .tif .tiff .bmp) → <name>.jpg, quality 4,
  at most --image-width wide (never upscaled).
- .png → <name>.png at most --image-width wide; stays PNG so screenshots and
  figures keep sharp text and transparency.
- Anything else (.svg, .gif, ...) is copied unchanged.

Files already in <assets-dir> without an original in <raw-dir> (diagram SVGs
from diagram.py, hand-made files) are left alone. Settings are not tracked:
after changing --crf or a width, rerun with --force. Clips longer than
--max-seconds are flagged, not cut: decide the cut, write it to raw/ as its own
file (ffmpeg -ss <start> -to <end> -i in.mov raw/<name>-clip.mov) and drop the
long original from raw/.
"""

import argparse
import shutil
import subprocess
import sys
from pathlib import Path

VIDEO = {".mp4", ".mov", ".m4v", ".webm", ".mkv", ".avi"}
PHOTO = {".jpg", ".jpeg", ".heic", ".webp", ".tif", ".tiff", ".bmp"}
BUDGET_MB = 5

p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
p.add_argument("raw", type=Path)
p.add_argument("assets", type=Path)
p.add_argument("--force", action="store_true", help="re-encode everything, e.g. after changing settings")
p.add_argument("--keep-audio", action="store_true")
p.add_argument("--video-width", type=int, default=640)
p.add_argument("--crf", type=int, default=30)
p.add_argument("--image-width", type=int, default=1600)
p.add_argument("--max-seconds", type=float, default=10)
args = p.parse_args()

if not args.raw.is_dir():
    sys.exit(f"no such folder: {args.raw}")
if not shutil.which("ffmpeg"):
    sys.exit("ffmpeg not found: install it (brew install ffmpeg / apt install ffmpeg)")
args.assets.mkdir(parents=True, exist_ok=True)


def ffmpeg(*a):
    r = subprocess.run(["ffmpeg", "-y", "-v", "error", *map(str, a)], capture_output=True, text=True)
    if r.returncode:
        sys.exit(f"ffmpeg failed on {a[1]}:\n{r.stderr.strip()}")


def duration(path: Path) -> float:
    r = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(path)],
                       capture_output=True, text=True)
    try:
        return float(r.stdout.strip())
    except ValueError:
        return 0.0


def outputs(src: Path) -> list[Path]:
    ext = src.suffix.lower()
    if ext in VIDEO:
        return [args.assets / f"{src.stem}.mp4", args.assets / f"{src.stem}-poster.jpg"]
    if ext in PHOTO:
        return [args.assets / f"{src.stem}.jpg"]
    return [args.assets / src.name]


def fresh(src: Path, outs: list[Path]) -> bool:
    return all(o.exists() and o.stat().st_mtime >= src.stat().st_mtime for o in outs)


def fit(width: int) -> str:
    # shrink to `width` if wider, never upscale; -2 keeps the height even for H.264
    return f"scale='min({width},iw)':-2"


sources = sorted(f for f in args.raw.iterdir() if f.is_file() and not f.name.startswith("."))
claimed: dict[Path, Path] = {}
done = skipped = 0
warnings = []

for src in sources:
    outs = outputs(src)
    clash = [o for o in outs if o in claimed]
    if clash:
        warnings.append(f"{src.name} and {claimed[clash[0]].name} both become {clash[0].name}: rename one, skipped {src.name}")
        continue
    claimed.update({o: src for o in outs})
    ext = src.suffix.lower()
    if ext in VIDEO and (d := duration(src)) > args.max_seconds:
        warnings.append(f"{src.name} is {d:.0f} s (> {args.max_seconds:.0f} s): cut it in raw/ and remove the long original")

    if not args.force and fresh(src, outs):
        skipped += 1
        continue

    if ext in VIDEO:
        audio = ["-c:a", "aac", "-b:a", "96k"] if args.keep_audio else ["-an"]
        ffmpeg("-i", src, "-vf", fit(args.video_width), "-c:v", "libx264", "-crf", args.crf, "-preset", "slow",
               "-pix_fmt", "yuv420p", "-movflags", "+faststart", *audio, outs[0])
        ffmpeg("-i", outs[0], "-frames:v", "1", "-q:v", "4", outs[1])
    elif ext in PHOTO:
        ffmpeg("-i", src, "-vf", fit(args.image_width), "-q:v", "4", outs[0])
    elif ext == ".png":
        ffmpeg("-i", src, "-vf", fit(args.image_width), outs[0])
    else:
        shutil.copy2(src, outs[0])
    done += 1
    before = src.stat().st_size / 1e6
    after = sum(o.stat().st_size for o in outs) / 1e6
    print(f"  {src.name} → {', '.join(o.name for o in outs)}  {before:.2f} → {after:.2f} MB")

total = sum(f.stat().st_size for f in args.assets.iterdir() if f.is_file()) / 1e6
print(f"{done} compressed · {skipped} up to date · assets/ {total:.2f} MB")
if total > BUDGET_MB:
    warnings.append(f"assets/ is {total:.1f} MB (> {BUDGET_MB} MB; base64 adds a third): shorten clips, lower --video-width or raise --crf, then --force")
for w in warnings:
    print(f"warning: {w}")
