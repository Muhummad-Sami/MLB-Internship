"""Read-only viewer to validate ball_annotations.json: draws boxes + track IDs frame by frame.

Usage:
    python viewer.py                       # every sequence under ../dataset
    python viewer.py "../dataset/Extracted frames 25th Sep door view" [--seq hiv00010] [--fps 5]

Keys:
    D / Right     next frame          A / Left    previous frame
    Space         play / pause        + / -       faster / slower
    N / P         next / previous sequence (video)
    T             toggle track trails L           toggle labels
    Q / Esc       quit
"""
from __future__ import annotations

import argparse
import json
import os
from pathlib import Path

import cv2
import numpy as np

# OpenCV's bundled Qt ships no fonts and cv2's import points it at an empty folder,
# which prints warnings on every window. Override after the import, before any window.
for _d in ("/usr/share/fonts/truetype/dejavu", "/usr/share/fonts/truetype", "/usr/share/fonts"):
    if os.path.isdir(_d):
        os.environ["QT_QPA_FONTDIR"] = _d
        break

from store import ANN_FILE, find_sequences, list_images

WIN = "Annotation viewer"
DEFAULT_ROOT = Path(__file__).resolve().parent.parent / "dataset"
TRAIL = 12          # past frames shown in a track's trail
# waitKeyEx codes for arrow keys differ per platform (Linux GTK/Qt, Windows)
LEFT_KEYS = {81, 65361, 2424832}
RIGHT_KEYS = {83, 65363, 2555904}


def track_color(tid: int | None) -> tuple[int, int, int]:
    """Same colours as the annotator's 'Colour by track ID' (golden-angle hues)."""
    if tid is None:
        return (60, 60, 255)  # red: no track ID
    hue = int(tid * 137.508) % 360
    sat = (255, 170, 220)[tid % 3]
    val = (255, 215)[(tid // 3) % 2]
    b, g, r = cv2.cvtColor(np.uint8([[[hue // 2, sat, val]]]), cv2.COLOR_HSV2BGR)[0, 0]
    return int(b), int(g), int(r)


class Seq:
    def __init__(self, folder: Path):
        self.folder = folder
        self.frames = list_images(folder)
        p = folder / ANN_FILE
        data = json.loads(p.read_text(encoding="utf-8")) if p.exists() else {}
        self.classes = data.get("classes", ["ball"])
        self.ann = data.get("frames", {})
        self.n_tracks = len({b.get("track_id") for f in self.ann.values() for b in f["boxes"]} - {None})
        self.n_reviewed = sum(f.get("reviewed", False) for f in self.ann.values())


def text(img, s, org, scale=0.6, color=(255, 255, 255), bg=None, thick=1):
    (w, h), base = cv2.getTextSize(s, cv2.FONT_HERSHEY_SIMPLEX, scale, thick)
    x, y = org
    if bg is not None:
        cv2.rectangle(img, (x, y - h - 4), (x + w + 6, y + base), bg, -1)
        lum = 0.114 * bg[0] + 0.587 * bg[1] + 0.299 * bg[2]
        color = (0, 0, 0) if lum > 140 else (255, 255, 255)
    cv2.putText(img, s, (x + 3, y - 2), cv2.FONT_HERSHEY_SIMPLEX, scale, color, thick, cv2.LINE_AA)


def render(seq: Seq, i: int, si: int, n_seqs: int, show_labels: bool, show_trails: bool, playing: bool):
    name = seq.frames[i]
    img = cv2.imread(str(seq.folder / name))
    if img is None:
        img = np.zeros((720, 1280, 3), np.uint8)
        text(img, f"Cannot read {name}", (40, 80), 1.0)
        return img
    H = img.shape[0]
    th = max(2, H // 400)
    sc = H / 1080 * 0.7
    fa = seq.ann.get(name)

    if fa is not None and show_trails:
        trails: dict[int, list[tuple[int, int]]] = {}
        for k in range(max(0, i - TRAIL), i + 1):
            for b in seq.ann.get(seq.frames[k], {}).get("boxes", []):
                if b.get("track_id") is not None:
                    trails.setdefault(b["track_id"], []).append(
                        (int((b["x1"] + b["x2"]) / 2), int((b["y1"] + b["y2"]) / 2)))
        for tid, pts in trails.items():
            if len(pts) > 1:
                cv2.polylines(img, [np.array(pts, np.int32)], False, track_color(tid), th, cv2.LINE_AA)

    if fa is not None:
        for b in fa["boxes"]:
            c = track_color(b.get("track_id"))
            p1, p2 = (int(b["x1"]), int(b["y1"])), (int(b["x2"]), int(b["y2"]))
            cv2.rectangle(img, p1, p2, c, th, cv2.LINE_AA)
            if show_labels:
                cls = b.get("cls", 0)
                parts = [seq.classes[cls] if cls < len(seq.classes) else f"cls{cls}"]
                if b.get("track_id") is not None:
                    parts.append(f"#{b['track_id']}")
                if b.get("conf") is not None and b.get("source") != "manual":
                    parts.append(f"{b['conf']:.2f}")
                text(img, " ".join(parts), (p1[0], max(p1[1], 25)), sc, bg=c, thick=max(1, th // 2))

    # status bar
    bar_h = int(46 * H / 1080) + 10
    cv2.rectangle(img, (0, 0), (img.shape[1], bar_h), (30, 30, 30), -1)
    if fa is None:
        status, scol = "NOT ANNOTATED", (0, 0, 255)
    elif fa.get("reviewed"):
        status, scol = "REVIEWED", (90, 200, 50)
    else:
        status, scol = "UNREVIEWED (auto)", (0, 160, 255)
    left = (f"[{si + 1}/{n_seqs}] {seq.folder.parent.name}/{seq.folder.name}   frame {i + 1}/{len(seq.frames)}  {name}   "
            f"boxes {len(fa['boxes']) if fa else 0}   tracks in video {seq.n_tracks}   "
            f"reviewed {seq.n_reviewed}/{len(seq.frames)}")
    text(img, left, (10, bar_h - 14), sc * 1.1, thick=max(1, th // 2))
    (sw, _), _ = cv2.getTextSize(status, cv2.FONT_HERSHEY_SIMPLEX, sc * 1.1, max(1, th // 2))
    text(img, status + ("   > PLAY" if playing else ""), (img.shape[1] - sw - 160, bar_h - 14),
         sc * 1.1, color=scol, thick=max(1, th // 2))
    return img


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("root", type=Path, nargs="?", default=DEFAULT_ROOT,
                    help=f"frames folder or folder of sequences (default: {DEFAULT_ROOT})")
    ap.add_argument("--seq", help="start at this sequence, e.g. hiv00010")
    ap.add_argument("--fps", type=float, default=5.0, help="playback speed")
    args = ap.parse_args()

    if not args.root.is_dir():
        raise SystemExit(f"Folder not found: {args.root}")
    seqs = find_sequences(args.root)
    if not seqs:   # e.g. dataset/ -> "Extracted frames …"/ -> hiv…/: search deeper
        seqs = sorted(d for d in args.root.rglob("*") if d.is_dir() and list_images(d)
                      and not any(part.startswith("_") for part in d.relative_to(args.root).parts))
    if not seqs:
        raise SystemExit(f"No images in {args.root}")
    si = next((k for k, s in enumerate(seqs) if s.name == args.seq), 0)
    seq, i = Seq(seqs[si]), 0
    labels, trails, playing, fps = True, True, False, args.fps

    cv2.namedWindow(WIN, cv2.WINDOW_NORMAL)
    cv2.resizeWindow(WIN, 1440, 810)
    print(__doc__.split("Keys:")[1])
    while True:
        cv2.imshow(WIN, render(seq, i, si, len(seqs), labels, trails, playing))
        key = cv2.waitKeyEx(int(1000 / fps) if playing else 0)
        if cv2.getWindowProperty(WIN, cv2.WND_PROP_VISIBLE) < 1:
            break
        k = key & 0xFF if key not in LEFT_KEYS | RIGHT_KEYS else None
        if key == -1:                       # playback tick
            if i < len(seq.frames) - 1:
                i += 1
            else:
                playing = False
        elif k in (ord("q"), 27):
            break
        elif key in RIGHT_KEYS or k == ord("d"):
            i = min(i + 1, len(seq.frames) - 1)
        elif key in LEFT_KEYS or k == ord("a"):
            i = max(i - 1, 0)
        elif k == ord(" "):
            playing = not playing
        elif k in (ord("+"), ord("=")):
            fps = min(fps * 1.5, 60)
        elif k == ord("-"):
            fps = max(fps / 1.5, 0.5)
        elif k in (ord("n"), ord("p")):
            si = (si + (1 if k == ord("n") else -1)) % len(seqs)
            seq, i = Seq(seqs[si]), 0
        elif k == ord("t"):
            trails = not trails
        elif k == ord("l"):
            labels = not labels
    cv2.destroyAllWindows()


if __name__ == "__main__":
    main()
