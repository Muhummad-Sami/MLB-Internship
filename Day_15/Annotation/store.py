"""Annotation data model, persistence (JSON + YOLO txt export) and undo/redo."""
from __future__ import annotations

import copy
import json
import os
import time
from dataclasses import dataclass, field
from pathlib import Path

IMAGE_EXTS = {".jpg", ".jpeg", ".png", ".bmp", ".webp"}
ANN_FILE = "ball_annotations.json"   # own files, so person annotations in the same folder are never touched
LABELS_DIR = "ball_labels"
DELETED_DIR = "_deleted"   # deleted frames are moved here, not destroyed
UNDO_LIMIT = 100

# Where a box comes from, short enough for the box tag and the object list. The tool is manual now, so new
# boxes are "manual" or "copy"; the detector tags are kept only so older auto-labelled files still display.
MODEL_TAG = {"yolo": "11x", "yolox": "xs", "merged": "both", "track": "track", "manual": "", "copy": ""}


def model_tag(source: str) -> str:
    """"11x" / "xs" / "both" for the detector that drew the box, "" for a box drawn by hand."""
    return MODEL_TAG.get(source, source)


@dataclass(eq=False)  # identity comparison: selection tracks Box objects, not values
class Box:
    x1: float
    y1: float
    x2: float
    y2: float
    cls: int = 0
    track_id: int | None = None
    conf: float | None = None
    source: str = "manual"  # manual | yolo | track

    def normalize(self) -> "Box":
        self.x1, self.x2 = sorted((self.x1, self.x2))
        self.y1, self.y2 = sorted((self.y1, self.y2))
        return self

    def clamp(self, w: int, h: int) -> "Box":
        self.x1 = min(max(self.x1, 0.0), w)
        self.x2 = min(max(self.x2, 0.0), w)
        self.y1 = min(max(self.y1, 0.0), h)
        self.y2 = min(max(self.y2, 0.0), h)
        return self

    @property
    def w(self) -> float:
        return self.x2 - self.x1

    @property
    def h(self) -> float:
        return self.y2 - self.y1

    @property
    def area(self) -> float:
        return max(self.w, 0.0) * max(self.h, 0.0)

    def contains(self, x: float, y: float) -> bool:
        return self.x1 <= x <= self.x2 and self.y1 <= y <= self.y2

    def iou(self, other: "Box") -> float:
        ix = max(0.0, min(self.x2, other.x2) - max(self.x1, other.x1))
        iy = max(0.0, min(self.y2, other.y2) - max(self.y1, other.y1))
        inter = ix * iy
        union = self.area + other.area - inter
        return inter / union if union > 0 else 0.0

    def to_dict(self) -> dict:
        d = {"x1": round(self.x1, 2), "y1": round(self.y1, 2),
             "x2": round(self.x2, 2), "y2": round(self.y2, 2),
             "cls": self.cls, "track_id": self.track_id, "source": self.source}
        if self.conf is not None:
            d["conf"] = round(self.conf, 4)
        return d

    @classmethod
    def from_dict(cls, d: dict) -> "Box":
        return cls(d["x1"], d["y1"], d["x2"], d["y2"], d.get("cls", 0),
                   d.get("track_id"), d.get("conf"), d.get("source", "manual"))


@dataclass
class FrameAnn:
    width: int
    height: int
    boxes: list[Box] = field(default_factory=list)
    reviewed: bool = False


def list_images(folder: Path) -> list[str]:
    try:
        return sorted(p.name for p in folder.iterdir()
                      if p.is_file() and p.suffix.lower() in IMAGE_EXTS)
    except OSError:
        return []


def find_sequences(root: Path) -> list[Path]:
    """`root` itself if it holds images, otherwise its sub-folders that do."""
    if list_images(root):
        return [root]
    return sorted(p for p in root.iterdir() if p.is_dir() and list_images(p))


def _atomic_write(path: Path, text: str) -> None:
    tmp = path.with_name(path.name + ".tmp")
    tmp.write_text(text, encoding="utf-8")
    for attempt in range(5):
        try:
            os.replace(tmp, path)
            return
        except PermissionError:   # Windows: target briefly locked (antivirus, indexer, editor)
            if attempt == 4:
                raise
            time.sleep(0.1)


class Sequence:
    """One folder of frames and its annotations.

    `ball_annotations.json` is the source of truth (keeps track IDs, confidence,
    review state). YOLO txt files in `labels/` are exported from it on save,
    for reviewed frames only, so unchecked auto boxes never reach training.
    A frame missing from `ann` has never been annotated; a frame present with
    an empty box list is an annotated negative (no balls).
    """

    def __init__(self, folder: Path, classes: list[str]):
        self.folder = folder
        self.classes = classes
        self.frames = list_images(folder)
        self.ann: dict[str, FrameAnn] = {}
        self.dirty: set[str] = set()
        self._undo: dict[str, list[list[Box]]] = {}
        self._redo: dict[str, list[list[Box]]] = {}
        self.load()
        self.sync_labels()

    @property
    def json_path(self) -> Path:
        return self.folder / ANN_FILE

    @property
    def labels_dir(self) -> Path:
        return self.folder / LABELS_DIR

    def path(self, frame: str) -> Path:
        return self.folder / frame

    # ---------------------------------------------------------------- io
    def load(self) -> None:
        if not self.json_path.exists():
            return
        data = json.loads(self.json_path.read_text(encoding="utf-8"))
        for name, fa in data.get("frames", {}).items():
            self.ann[name] = FrameAnn(fa["width"], fa["height"],
                                      [Box.from_dict(b) for b in fa.get("boxes", [])],
                                      fa.get("reviewed", False))

    def save(self) -> None:
        if not self.dirty:
            return
        data = {
            "version": 1,
            "classes": self.classes,
            "frames": {
                name: {"width": fa.width, "height": fa.height, "reviewed": fa.reviewed,
                       "boxes": [b.to_dict() for b in fa.boxes]}
                for name, fa in sorted(self.ann.items())
            },
        }
        _atomic_write(self.json_path, json.dumps(data, indent=1))
        for name in self.dirty:
            self._write_label(name)
        self.dirty.clear()

    def label_path(self, frame: str) -> Path:
        return self.labels_dir / (Path(frame).stem + ".txt")

    def _write_label(self, frame: str) -> None:
        fa = self.ann.get(frame)
        path = self.label_path(frame)
        if fa is not None and fa.reviewed:
            self.labels_dir.mkdir(exist_ok=True)
            _atomic_write(path, self._yolo_txt(fa))
        else:
            path.unlink(missing_ok=True)

    def sync_labels(self) -> None:
        """Bring labels/ in line with the review state (folders saved by older versions)."""
        for name in self.frames:
            fa = self.ann.get(name)
            if (fa is not None and fa.reviewed) != self.label_path(name).exists():
                self._write_label(name)

    @staticmethod
    def _yolo_txt(fa: FrameAnn) -> str:
        lines = []
        for b in fa.boxes:
            cx = (b.x1 + b.x2) / 2 / fa.width
            cy = (b.y1 + b.y2) / 2 / fa.height
            lines.append(f"{b.cls} {cx:.6f} {cy:.6f} {b.w / fa.width:.6f} {b.h / fa.height:.6f}")
        return "\n".join(lines) + ("\n" if lines else "")

    # ------------------------------------------------------------ access
    def get_or_create(self, frame: str, width: int, height: int) -> FrameAnn:
        fa = self.ann.get(frame)
        if fa is None:
            fa = self.ann[frame] = FrameAnn(width, height)
            self.dirty.add(frame)
        return fa

    def mark_dirty(self, frame: str) -> None:
        self.dirty.add(frame)

    def next_track_id(self) -> int:
        ids = [b.track_id for fa in self.ann.values() for b in fa.boxes if b.track_id is not None]
        return max(ids, default=0) + 1

    def delete_frame(self, frame: str) -> None:
        """Move the image to `_deleted/` (recoverable by moving it back) and drop its annotation.

        The next save() rewrites ball_annotations.json without it and removes its label file.
        """
        dst = self.folder / DELETED_DIR
        dst.mkdir(exist_ok=True)
        os.replace(self.path(frame), dst / frame)
        self.frames.remove(frame)
        self.ann.pop(frame, None)
        self._undo.pop(frame, None)
        self._redo.pop(frame, None)
        self.dirty.add(frame)

    def frames_with_track(self, track_id: int) -> list[str]:
        return [n for n, fa in self.ann.items() if any(b.track_id == track_id for b in fa.boxes)]

    # ----------------------------------------------------------- history
    def push_undo(self, frame: str, snapshot: list[Box]) -> None:
        stack = self._undo.setdefault(frame, [])
        stack.append(snapshot)
        del stack[:-UNDO_LIMIT]
        self._redo.pop(frame, None)

    def snapshot(self, frame: str) -> list[Box]:
        fa = self.ann.get(frame)
        return copy.deepcopy(fa.boxes) if fa else []

    def undo(self, frame: str) -> bool:
        return self._swap(frame, self._undo, self._redo)

    def redo(self, frame: str) -> bool:
        return self._swap(frame, self._redo, self._undo)

    def _swap(self, frame: str, src: dict, dst: dict) -> bool:
        stack = src.get(frame)
        fa = self.ann.get(frame)
        if not stack or fa is None:
            return False
        dst.setdefault(frame, []).append(copy.deepcopy(fa.boxes))
        fa.boxes[:] = stack.pop()
        self.dirty.add(frame)
        return True
