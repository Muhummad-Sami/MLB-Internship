"""Main window: panels, toolbars, navigation, editing and saving (manual annotation, no model inference)."""
from __future__ import annotations

import copy
import hashlib
from pathlib import Path

from PySide6.QtCore import QSettings, Qt, QTimer
from PySide6.QtGui import QAction, QActionGroup, QColor, QIcon, QImage, QKeySequence, QPixmap
from PySide6.QtWidgets import (
    QAbstractItemView, QCheckBox, QComboBox, QDockWidget, QFileDialog, QHBoxLayout,
    QInputDialog, QLabel, QListWidget, QListWidgetItem, QMainWindow, QMenu, QMessageBox,
    QPushButton, QSlider, QToolBar, QVBoxLayout, QWidget,
)

from canvas import Canvas
from store import ANN_FILE, Box, FrameAnn, Sequence, find_sequences, list_images, model_tag

HERE = Path(__file__).resolve().parent
CLASSES_FILE = HERE / "classes.txt"
PALETTE = ["#ff3b30", "#34c759", "#0a84ff", "#ffcc00", "#af52de", "#ff9500",
           "#00c7be", "#ff2d55", "#a2845e", "#5ac8fa"]
MATCH_IOU = 0.5
THUMB_W = 160       # frames are compared on grey thumbnails this wide
PIX_DIFF = 40       # grey-level change that counts as "this pixel changed" (25 took JPEG noise / light for change)
CARRY_SIM = 0.9     # next frame at least this unchanged -> the edits of the previous frame are carried over;
                    # a box region at least this unchanged keeps the previous (corrected) box as it was
STILL_THERE = 0.6   # a box only in the previous frame is carried while its region is at least this unchanged

SHORTCUTS = [
    ("Tools", [("V", "Select / edit mode"), ("W  or  B", "Draw box mode"),
               ("Drag empty space (zoomed in)  /  Space + drag  /  middle drag", "Pan"), ("Mouse wheel", "Zoom at cursor"),
               ("F", "Fit image to window")]),
    ("Boxes", [("Click", "Select box (highlighted, with handles)"),
               ("Ctrl/Shift + click", "Add / remove box from selection"),
               ("Drag on empty area", "Rubber-band select"),
               ("Click empty area / Esc", "Deselect all"),
               ("Drag box / handles", "Move / resize"),
               ("Ctrl + arrow keys (+Shift = 10px)", "Nudge selected"),
               ("Delete / Backspace", "Delete selected"),
               ("1 – 9", "Pick class (and apply to selected boxes)"),
               ("Right-click / double-click box", "Box menu: class, delete, same ball in all frames"),
               ("Ctrl+A", "Select all"), ("Ctrl+C / Ctrl+V", "Copy / paste boxes"),
               ("C", "Copy boxes from previous frame"),
               ("Ctrl+Z / Ctrl+Y", "Undo / redo")]),
    ("Frames", [("D / →   and   A / ←", "Next / previous frame (Next marks reviewed + saves label; an unreviewed "
                                          "next frame ≥90% the same starts from this frame's edits, Ctrl+Z undoes)"),
                ("N", "Next unreviewed frame"),
                ("Home / End", "First / last frame"), ("R", "Toggle reviewed"),
                ("Ctrl+Delete", "Delete this frame (image moved to _deleted/)"),
                ("Ctrl+S", "Save (also auto-saves)")]),
    ("View", [("L", "Toggle labels"), ("H", "Hide / show boxes"), ("K", "Colour per ball / per class")]),
]


def load_classes() -> list[str]:
    if CLASSES_FILE.exists():
        names = [l.strip() for l in CLASSES_FILE.read_text(encoding="utf-8").splitlines() if l.strip()]
        if names:
            return names
    return ["ball"]


def path_key(prefix: str, path: Path) -> str:
    """QSettings key for a folder: raw paths break on Windows (backslashes, drive colons)."""
    return f"{prefix}/{hashlib.md5(str(path).encode()).hexdigest()[:16]}"


def color_icon(color: QColor, size: int = 14) -> QIcon:
    pm = QPixmap(size, size)
    pm.fill(color)
    return QIcon(pm)


def match_boxes(a: list[Box], b: list[Box], thr: float = MATCH_IOU) -> list[tuple[Box, Box]]:
    """Greedy one-to-one IoU matching."""
    pairs = sorted(((x.iou(y), i, j) for i, x in enumerate(a) for j, y in enumerate(b)), reverse=True)
    used_a, used_b, out = set(), set(), []
    for iou, i, j in pairs:
        if iou < thr:
            break
        if i not in used_a and j not in used_b:
            used_a.add(i); used_b.add(j)
            out.append((a[i], b[j]))
    return out


def thumbnail(img: QImage) -> tuple[bytes, int, int]:
    """Grey THUMB_W-wide copy of a frame as raw bytes (row padding removed), width, height."""
    g = img.scaledToWidth(THUMB_W, Qt.SmoothTransformation).convertToFormat(QImage.Format_Grayscale8)
    w, h, bpl = g.width(), g.height(), g.bytesPerLine()
    raw = bytes(g.constBits())
    return b"".join(raw[y * bpl:y * bpl + w] for y in range(h)), w, h


class FrameDiff:
    """Which thumbnail pixels changed between two frames, and how unchanged a box region is."""

    def __init__(self, a: tuple[bytes, int, int], b: tuple[bytes, int, int], img_w: int):
        self.w, self.h = a[1], a[2]
        self.s = self.w / img_w
        self.changed = bytes(abs(x - y) > PIX_DIFF for x, y in zip(a[0], b[0]))
        self.sim = 1 - sum(self.changed) / max(len(self.changed), 1)

    def region_sim(self, b: Box) -> float:
        x0, x1 = (min(max(int(v * self.s), 0), self.w) for v in (b.x1, b.x2 + 1 / self.s))
        y0, y1 = (min(max(int(v * self.s), 0), self.h) for v in (b.y1, b.y2 + 1 / self.s))
        n = (x1 - x0) * (y1 - y0)
        if n <= 0:
            return 1.0
        return 1 - sum(sum(self.changed[y * self.w + x0:y * self.w + x1]) for y in range(y0, y1)) / n


def carry_edits(prev: list[Box], cur: list[Box], diff: FrameDiff) -> tuple[list[Box], dict]:
    """The reviewed previous frame's boxes merged with this frame's auto boxes (see show_frame)."""
    pairs = match_boxes(prev, cur)
    left_p = [p for p in prev if all(p is not x for x, _ in pairs)]
    left_c = [c for c in cur if all(c is not y for _, y in pairs)]
    for p in list(left_p):                       # same ball, box corrected a lot: pair by track ID
        c = next((c for c in left_c if c.track_id is not None and c.track_id == p.track_id), None)
        if c is not None:
            pairs.append((p, c)); left_p.remove(p); left_c.remove(c)
    out, n = [], {"kept": 0, "moved": 0, "carried": 0, "new": 0, "removed": 0}

    def carry(p: Box) -> Box:
        b = copy.deepcopy(p)
        b.source, b.conf = "copy", None
        return b

    for p, c in pairs:
        if diff.region_sim(p) >= CARRY_SIM:      # nothing moved there: keep the corrected box
            out.append(carry(p)); n["kept"] += 1
        else:                                    # ball moved: the new box, with the previous ID / class
            b = copy.deepcopy(c)
            b.track_id, b.cls = p.track_id, p.cls
            out.append(b); n["moved"] += 1
    for p in left_p:                             # drawn by hand / missed by the model: still there?
        if diff.region_sim(p) >= STILL_THERE:
            out.append(carry(p)); n["carried"] += 1
    used = {b.track_id for b in out}
    for c in left_c:                             # unchanged region the previous frame had no box in:
        if diff.region_sim(c) >= CARRY_SIM:      # a box deleted there, so delete it again
            n["removed"] += 1
            continue
        b = copy.deepcopy(c)
        if b.track_id in used:
            b.track_id = None
        out.append(b); n["new"] += 1
    return out, n


class MainWindow(QMainWindow):
    def __init__(self, start: str | None = None):
        super().__init__()
        self.setWindowTitle("Ball Annotator")
        self.resize(1500, 900)
        self.settings = QSettings("ball-annotation", "annotator")   # separate from the person tool

        self.classes = load_classes()
        self.root: Path | None = None
        self.sequences: list[Path] = []
        self.seq: Sequence | None = None
        self.idx = -1
        self.cur_fa: FrameAnn | None = None   # may be unregistered until first edit/result
        self.clipboard: list[Box] = []
        self.obj_boxes: list[Box] = []
        self._thumb: tuple[Path, tuple] | None = None   # thumbnail of the frame on screen
        self._carried: set[Path] = set()                # frames that already got the previous frame's edits

        self._build_canvas()
        self._build_docks()
        self._build_actions()
        self._build_toolbars()
        self._build_statusbar()
        self.refresh_classes()

        self.autosave = QTimer(self, interval=10_000, timeout=self.save)
        self.autosave.start()

        if self.settings.value("geometry"):
            self.restoreGeometry(self.settings.value("geometry"))
            self.restoreState(self.settings.value("state"))
        start = start or self.settings.value("last_root")
        if start and Path(start).is_dir():
            QTimer.singleShot(0, lambda: self.open_root(Path(start)))

    # ================================================================ UI
    def _build_canvas(self) -> None:
        self.canvas = Canvas()
        self.canvas.selectionChanged.connect(self.sync_object_selection)
        self.canvas.edited.connect(self.on_canvas_edited)
        self.canvas.boxDrawn.connect(self.on_box_drawn)
        self.canvas.contextRequested.connect(self.show_box_menu)
        self.canvas.cursorMoved.connect(
            lambda x, y: self.coord_label.setText(f"x {x:.0f}  y {y:.0f}   zoom {self.canvas.scale * 100:.0f}%"))

        self.slider = QSlider(Qt.Horizontal)
        self.slider.setMinimum(0)
        self.slider.valueChanged.connect(lambda v: self.show_frame(v))
        self.frame_label = QLabel("–")
        self.frame_label.setMinimumWidth(220)
        self.reviewed_box = QCheckBox("Reviewed (R)")
        self.reviewed_box.clicked.connect(lambda: self.toggle_reviewed())

        bar = QHBoxLayout()
        bar.setContentsMargins(8, 4, 8, 4)
        for w in (self.frame_label, self.slider, self.reviewed_box):
            bar.addWidget(w)
        bar.setStretch(1, 1)
        central = QWidget()
        lay = QVBoxLayout(central)
        lay.setContentsMargins(0, 0, 0, 0)
        lay.setSpacing(0)
        lay.addWidget(self.canvas, 1)
        lay.addLayout(bar)
        self.setCentralWidget(central)

    def _dock(self, title: str, widget: QWidget, area=Qt.RightDockWidgetArea) -> QDockWidget:
        d = QDockWidget(title, self)
        d.setObjectName(title)
        d.setWidget(widget)
        self.addDockWidget(area, d)
        return d

    def _build_docks(self) -> None:
        # classes
        self.class_list = QListWidget()
        self.class_list.itemClicked.connect(lambda it: self.set_class(self.class_list.row(it)))
        add_btn, ren_btn = QPushButton("+ Add"), QPushButton("Rename")
        add_btn.clicked.connect(self.add_class)
        ren_btn.clicked.connect(self.rename_class)
        w = QWidget(); v = QVBoxLayout(w); v.setContentsMargins(4, 4, 4, 4)
        v.addWidget(self.class_list)
        h = QHBoxLayout(); h.addWidget(add_btn); h.addWidget(ren_btn); v.addLayout(h)
        self._dock("Classes", w)

        # objects on current frame
        self.obj_list = QListWidget()
        self.obj_list.setSelectionMode(QAbstractItemView.ExtendedSelection)
        self.obj_list.itemSelectionChanged.connect(self.on_object_list_selection)
        self.obj_list.setContextMenuPolicy(Qt.CustomContextMenu)
        self.obj_list.customContextMenuRequested.connect(
            lambda p: self.canvas.selected and self.show_box_menu(
                self.canvas.selected[0], self.obj_list.mapToGlobal(p)))
        self.obj_dock = self._dock("Objects", self.obj_list)

        # frames
        self.frame_list = QListWidget()
        self.frame_list.setUniformItemSizes(True)
        self.frame_list.currentRowChanged.connect(lambda r: self.show_frame(r))
        self.frames_dock = self._dock("Frames", self.frame_list)

    def _act(self, text, slot, shortcut=None, checkable=False, checked=False, tip=None) -> QAction:
        a = QAction(text, self)
        if shortcut:
            a.setShortcuts([QKeySequence(s) for s in (shortcut if isinstance(shortcut, list) else [shortcut])])
        a.setCheckable(checkable)
        if checkable:
            a.setChecked(checked)
            a.toggled.connect(slot)
        else:
            a.triggered.connect(slot)
        keys = "  /  ".join(s.toString(QKeySequence.NativeText) for s in a.shortcuts())
        a.setToolTip(f"{tip or text}" + (f"   [{keys}]" if keys else ""))
        self.addAction(a)   # shortcuts work even when the menu/toolbar is hidden
        return a

    def _build_actions(self) -> None:
        A = self._act
        self.a_open = A("Open folder…", self.choose_root, "Ctrl+O")
        self.a_save = A("Save", self.save, "Ctrl+S")
        self.a_quit = A("Quit", self.close, "Ctrl+Q")

        self.a_undo = A("Undo", self.undo, "Ctrl+Z")
        self.a_redo = A("Redo", self.redo, ["Ctrl+Y", "Ctrl+Shift+Z"])
        self.a_selall = A("Select all", self.canvas.select_all, "Ctrl+A")
        self.a_delete = A("Delete selected", self.canvas.delete_selected, ["Delete", "Backspace"])
        self.a_copy = A("Copy boxes", self.copy_boxes, "Ctrl+C")
        self.a_paste = A("Paste boxes", self.paste_boxes, "Ctrl+V")
        self.a_prevcopy = A("Copy from previous frame", self.copy_from_previous, "C")
        self.a_review = A("Toggle reviewed", self.toggle_reviewed, "R")
        self.a_del_frame = A("Delete frame", self.delete_frame, "Ctrl+Delete",
                             tip="Remove this frame from the dataset (image moved to _deleted/, recoverable)")

        self.a_select = A("Select", lambda on: on and self.set_mode("select"), "V", True, True,
                          "Select / move / resize boxes (V)")
        self.a_draw = A("Draw box", lambda on: on and self.set_mode("draw"), ["W", "B"], True, False,
                        "Draw a new bounding box (W)")
        grp = QActionGroup(self)
        grp.addAction(self.a_select); grp.addAction(self.a_draw)

        self.a_fit = A("Fit", self.canvas.fit, "F")
        self.a_zin = A("Zoom in", lambda: self.canvas.zoom(1.25), ["=", "+"])
        self.a_zout = A("Zoom out", lambda: self.canvas.zoom(0.8), "-")
        self.a_labels = A("Labels", self.toggle_labels, "L", True, True)
        self.a_boxes = A("Boxes", self.toggle_boxes, "H", True, True)
        self.a_trackcol = A("Colour per ball", self.toggle_track_color, "K", True,
                            self.settings.value("color_by_track", True, type=bool))
        self.canvas.color_by_track = self.a_trackcol.isChecked()

        self.a_prev = A("◀ Prev", lambda: self.go(-1), ["A", "Left"])
        self.a_next = A("Next ▶", lambda: self.go(1), ["D", "Right"],
                        tip="Next frame: marks this frame reviewed and saves its label")
        self.a_next_unrev = A("Next unreviewed", self.next_unreviewed, "N")
        self.a_first = A("First", lambda: self.show_frame(0), "Home")
        self.a_last = A("Last", lambda: self.seq and self.show_frame(len(self.seq.frames) - 1), "End")
        self.a_help = A("Keyboard shortcuts", self.show_shortcuts, "F1")

        for i in range(9):
            A(f"Class {i + 1}", lambda _=False, i=i: self.set_class(i, apply=True), str(i + 1))

        mb = self.menuBar()
        m = mb.addMenu("&File")
        for a in (self.a_open, self.a_save, None, self.a_quit):
            m.addSeparator() if a is None else m.addAction(a)
        m = mb.addMenu("&Edit")
        for a in (self.a_undo, self.a_redo, None, self.a_selall, self.a_delete, self.a_copy,
                  self.a_paste, self.a_prevcopy, None, self.a_review, self.a_del_frame):
            m.addSeparator() if a is None else m.addAction(a)
        m = mb.addMenu("&View")
        for a in (self.a_fit, self.a_zin, self.a_zout, None, self.a_labels, self.a_boxes, self.a_trackcol):
            m.addSeparator() if a is None else m.addAction(a)
        m = mb.addMenu("&Go")
        for a in (self.a_prev, self.a_next, self.a_next_unrev, self.a_first, self.a_last):
            m.addAction(a)
        self.a_auto_review = QAction("Mark frame reviewed when moving on", self, checkable=True)
        self.a_auto_review.setChecked(self.settings.value("auto_review", True, type=bool))
        m.addSeparator(); m.addAction(self.a_auto_review)
        self.a_carry = QAction(f"Carry edits to the next frame when it is ≥{CARRY_SIM:.0%} the same", self,
                               checkable=True)
        self.a_carry.setChecked(self.settings.value("carry_edits", True, type=bool))
        m.addAction(self.a_carry)
        mb.addMenu("&Help").addAction(self.a_help)

    def _build_toolbars(self) -> None:
        tb = QToolBar("Tools"); tb.setObjectName("Tools")
        tb.setToolButtonStyle(Qt.ToolButtonTextOnly)
        self.addToolBar(Qt.LeftToolBarArea, tb)
        for a in (self.a_select, self.a_draw, None, self.a_fit, self.a_zin, self.a_zout, None,
                  self.a_labels, self.a_boxes, self.a_trackcol, None, self.a_undo, self.a_redo, self.a_delete):
            tb.addSeparator() if a is None else tb.addAction(a)

        tb = QToolBar("Navigation"); tb.setObjectName("Navigation")
        self.addToolBar(tb)
        tb.addAction(self.a_open)
        self.seq_combo = QComboBox()
        self.seq_combo.setMinimumWidth(200)
        self.seq_combo.activated.connect(lambda i: self.open_sequence(i))
        tb.addWidget(QLabel(" Sequence "))
        tb.addWidget(self.seq_combo)
        tb.addSeparator()
        for a in (self.a_prev, self.a_next, self.a_next_unrev, None, self.a_save, None, self.a_del_frame):
            tb.addSeparator() if a is None else tb.addAction(a)

    def _build_statusbar(self) -> None:
        sb = self.statusBar()
        self.coord_label = QLabel("")
        self.count_label = QLabel("")
        sb.addPermanentWidget(self.count_label)
        sb.addPermanentWidget(self.coord_label)

    # =========================================================== classes
    def class_colors(self) -> list[QColor]:
        return [QColor(PALETTE[i % len(PALETTE)]) for i in range(len(self.classes))]

    def refresh_classes(self) -> None:
        colors = self.class_colors()
        self.canvas.set_classes(self.classes, colors)
        self.class_list.clear()
        for i, (n, c) in enumerate(zip(self.classes, colors)):
            self.class_list.addItem(QListWidgetItem(color_icon(c), f"{i + 1}   {n}" if i < 9 else f"     {n}"))
        self.class_list.setCurrentRow(min(self.canvas.current_class, len(self.classes) - 1))
        if self.seq:
            self.seq.classes = self.classes
        self.refresh_objects()

    def save_classes(self) -> None:
        CLASSES_FILE.write_text("\n".join(self.classes) + "\n", encoding="utf-8")

    def set_class(self, i: int, apply: bool = True) -> None:
        if not 0 <= i < len(self.classes):
            return
        self.canvas.current_class = i
        self.class_list.setCurrentRow(i)
        if apply and self.canvas.selected:
            self.canvas.set_class_of_selected(i)
        self.statusBar().showMessage(f"Class: {self.classes[i]}", 2000)

    def add_class(self) -> None:
        name, ok = QInputDialog.getText(self, "Add class", "Class name:")
        name = name.strip()
        if ok and name and name not in self.classes:
            self.classes.append(name)
            self.save_classes()
            self.refresh_classes()
            self.set_class(len(self.classes) - 1, apply=False)

    def rename_class(self) -> None:
        i = self.class_list.currentRow()
        if i < 0:
            return
        name, ok = QInputDialog.getText(self, "Rename class", "New name:", text=self.classes[i])
        name = name.strip()
        if ok and name and name not in self.classes:
            self.classes[i] = name
            self.save_classes()
            self.refresh_classes()
            if self.seq:   # class names are stored in ball_annotations.json
                self.seq.dirty.update(self.seq.ann)

    # ===================================================== folder / seq
    def choose_root(self) -> None:
        start = str(self.root or HERE.parent / "dataset")
        d = QFileDialog.getExistingDirectory(self, "Open frames folder (or a folder of sequences)", start)
        if d:
            self.open_root(Path(d))

    def open_root(self, root: Path) -> None:
        root = root.resolve()
        start = None
        if list_images(root):
            # a single video folder was opened: list all its sibling videos, starting at this one
            siblings = find_sequences(root.parent) if root.parent != root else []
            if len(siblings) > 1 and root in siblings:
                start, root = root.name, root.parent
        seqs = find_sequences(root)
        if not seqs:
            QMessageBox.warning(self, "No images", f"No images found in\n{root}\nor its sub-folders.")
            return
        self.save()
        self.root, self.sequences = root, seqs
        self.settings.setValue("last_root", str(root))
        self.seq_combo.clear()
        for s in seqs:
            self.seq_combo.addItem(self._seq_title(s))
        last = start or self.settings.value(path_key("last_seq", root), "")
        names = [s.name for s in seqs]
        self.open_sequence(names.index(last) if last in names else 0)

    def _seq_title(self, folder: Path) -> str:
        n = len(list_images(folder))
        reviewed = 0
        ann = folder / ANN_FILE
        if ann.exists():
            try:
                import json
                reviewed = sum(f.get("reviewed", False) for f in json.loads(ann.read_text(encoding="utf-8"))["frames"].values())
            except (ValueError, KeyError):
                pass
        busy = "" if (folder / ".done").exists() or not any(
            (p / ".done").exists() for p in self.sequences) else "  (extracting…)"
        return f"{folder.name}   [{reviewed}/{n}]{busy}"

    def open_sequence(self, i: int) -> None:
        if not 0 <= i < len(self.sequences):
            return
        if self.seq is not None:
            self.save()
            old = self.sequences.index(self.seq.folder) if self.seq.folder in self.sequences else -1
            if old >= 0:
                self.seq_combo.setItemText(old, self._seq_title(self.seq.folder))
        folder = self.sequences[i]
        try:
            self.seq = Sequence(folder, self.classes)
        except Exception as e:
            QMessageBox.critical(self, "Could not load annotations", f"{folder}\n\n{e}")
            return
        self.settings.setValue(path_key("last_seq", self.root), folder.name)
        self.seq_combo.setCurrentIndex(i)
        self.setWindowTitle(f"Ball Annotator — {folder}")
        self.frame_list.clear()
        for k in range(len(self.seq.frames)):
            self.frame_list.addItem(QListWidgetItem())
            self.update_frame_item(k)
        self.slider.blockSignals(True)
        self.slider.setMaximum(max(len(self.seq.frames) - 1, 0))
        self.slider.blockSignals(False)
        self.idx = -1
        start = int(self.settings.value(path_key("last_frame", folder), 0))
        self.show_frame(min(start, len(self.seq.frames) - 1), fit=True)

    # ============================================================ frames
    def frame_name(self, i: int | None = None) -> str:
        return self.seq.frames[self.idx if i is None else i]

    def update_frame_item(self, i: int) -> None:
        it = self.frame_list.item(i)
        if it is None:
            return
        fa = self.seq.ann.get(self.seq.frames[i])
        if fa is None:
            mark, color = "○", QColor(140, 140, 140)
        elif fa.reviewed:
            mark, color = "✔", QColor(52, 199, 89)
        else:
            mark, color = "●", QColor(255, 159, 10)
        n = f"  ({len(fa.boxes)})" if fa is not None else ""
        it.setText(f"{mark}  {self.seq.frames[i]}{n}")
        it.setForeground(color)

    def show_frame(self, i: int, fit: bool = False) -> None:
        if not self.seq or not 0 <= i < len(self.seq.frames):
            return
        if i == self.idx and not fit:
            return
        self.save()
        name = self.seq.frames[i]
        pm = QPixmap(str(self.seq.path(name)))
        if pm.isNull():
            self.statusBar().showMessage(f"Could not read {name}", 5000)
            return
        old, prev_thumb = self.idx, self._thumb
        self.idx = i
        self._thumb = (self.seq.path(name), thumbnail(pm.toImage()))
        self.settings.setValue(path_key("last_frame", self.seq.folder), i)
        fa = self.seq.ann.get(name)
        if fa is None:
            fa = FrameAnn(pm.width(), pm.height())
        self.cur_fa = fa
        self.canvas.frame_reviewed = fa.reviewed
        self.canvas.set_image(pm, fa.boxes, keep_view=not fit)
        if old == i - 1 >= 0 and prev_thumb and prev_thumb[0] == self.seq.path(self.frame_name(old)):
            self.carry_from_previous(prev_thumb[1])

        self.slider.blockSignals(True); self.slider.setValue(i); self.slider.blockSignals(False)
        self.frame_list.blockSignals(True)
        self.frame_list.setCurrentRow(i)
        self.frame_list.blockSignals(False)
        self.refresh_frame_info()
        self.refresh_objects()

    def carry_from_previous(self, prev_thumb: tuple) -> None:
        """Stepped one frame on from a reviewed frame to an unreviewed one that looks almost the same:
        start from the previous frame's corrected boxes instead of the raw auto boxes (once per frame,
        through undo, so Ctrl+Z gives the auto boxes back). See carry_edits for the rules."""
        name = self.frame_name()
        prev = self.seq.ann.get(self.frame_name(self.idx - 1))
        path = self.seq.path(name)
        if not self.a_carry.isChecked() or self.cur_fa.reviewed or path in self._carried \
                or prev is None or not prev.reviewed:
            return
        diff = FrameDiff(prev_thumb, self._thumb[1], self.cur_fa.width)
        if diff.sim < CARRY_SIM:
            return
        self._carried.add(path)
        boxes, n = carry_edits(prev.boxes, self.cur_fa.boxes, diff)
        self._replace_boxes(boxes)
        self.statusBar().showMessage(
            f"{diff.sim:.0%} same as the previous frame: {n['kept']} corrected boxes kept, {n['moved']} moved, "
            f"{n['carried']} hand-drawn carried, {n['new']} new, {n['removed']} deleted again   (Ctrl+Z: undo)", 6000)

    def frame_ann(self, name: str, w: int, h: int) -> FrameAnn:
        """Registered FrameAnn for `name`, adopting the on-screen one if it is still pending."""
        if name not in self.seq.ann and self.cur_fa is not None and self.idx >= 0 and name == self.frame_name():
            self.seq.ann[name] = self.cur_fa
            self.seq.mark_dirty(name)
        return self.seq.get_or_create(name, w, h)

    def accept_current(self) -> None:
        """Moving on from a frame = accepting it: mark reviewed so its YOLO label is written.

        A frame with no annotation yet counts too (an empty label = no balls).
        """
        if not self.seq or self.idx < 0 or not self.a_auto_review.isChecked():
            return
        name = self.frame_name()
        fa = self.frame_ann(name, self.cur_fa.width, self.cur_fa.height)
        if not fa.reviewed:
            fa.reviewed = True
            self.seq.mark_dirty(name)
            self.update_frame_item(self.idx)

    def go(self, delta: int) -> None:
        if not self.seq:
            return
        if delta > 0:
            self.accept_current()
        self.show_frame(min(max(self.idx + delta, 0), len(self.seq.frames) - 1))   # saves

    def next_unreviewed(self) -> None:
        if not self.seq:
            return
        self.accept_current()
        n = len(self.seq.frames)
        for k in range(1, n + 1):
            j = (self.idx + k) % n
            fa = self.seq.ann.get(self.seq.frames[j])
            if fa is None or not fa.reviewed:
                self.show_frame(j)
                return
        self.statusBar().showMessage("Every frame in this sequence is reviewed 🎉", 4000)

    def delete_frame(self) -> None:
        if not self.seq or self.idx < 0:
            return
        name = self.frame_name()
        if QMessageBox.question(
                self, "Delete frame",
                f"Delete {name} from this sequence?\n\nIts boxes and label are removed. The image is "
                f"moved to {self.seq.folder.name}/_deleted/ (move it back to restore).") != QMessageBox.Yes:
            return
        try:
            self.seq.delete_frame(name)
        except OSError as e:
            QMessageBox.critical(self, "Delete failed", str(e))
            return
        self.save()
        i = self.idx
        self.frame_list.blockSignals(True)
        self.frame_list.takeItem(i)
        self.frame_list.blockSignals(False)
        self.slider.blockSignals(True)
        self.slider.setMaximum(max(len(self.seq.frames) - 1, 0))
        self.slider.blockSignals(False)
        self.idx = -1
        if self.seq.frames:
            self.show_frame(min(i, len(self.seq.frames) - 1))
        self.statusBar().showMessage(f"Deleted {name} (moved to _deleted/)", 5000)

    def toggle_reviewed(self) -> None:
        if not self.seq or self.idx < 0:
            return
        name = self.frame_name()
        fa = self.frame_ann(name, self.cur_fa.width, self.cur_fa.height)
        fa.reviewed = not fa.reviewed
        self.seq.mark_dirty(name)
        self.canvas.frame_reviewed = fa.reviewed
        self.canvas.update()
        self.update_frame_item(self.idx)
        self.refresh_frame_info()

    def refresh_frame_info(self) -> None:
        if not self.seq or self.idx < 0:
            return
        fa = self.seq.ann.get(self.frame_name())
        self.frame_label.setText(f"{self.idx + 1} / {len(self.seq.frames)}   {self.frame_name()}")
        self.reviewed_box.setChecked(bool(fa and fa.reviewed))
        done = sum(f.reviewed for f in self.seq.ann.values())
        self.count_label.setText(f"{len(self.canvas.boxes)} boxes   |   reviewed {done}/{len(self.seq.frames)}")
        self.frames_dock.setWindowTitle(f"Frames  ({done}/{len(self.seq.frames)} reviewed)")

    # =========================================================== objects
    def refresh_objects(self) -> None:
        self.obj_list.blockSignals(True)
        self.obj_list.clear()
        self.obj_boxes = list(self.canvas.boxes)
        for b in self.obj_boxes:
            tag = model_tag(b.source)
            src = "manual" if not tag else \
                f"{tag} {b.conf:.2f}" if b.conf is not None else tag
            it = QListWidgetItem(color_icon(self.canvas.color_for(b)),
                                 f"{self.canvas.class_name(b.cls):<12} {src}")
            self.obj_list.addItem(it)
        self.obj_list.blockSignals(False)
        self.obj_dock.setWindowTitle(f"Objects  ({len(self.obj_boxes)})")
        self.sync_object_selection()

    def sync_object_selection(self) -> None:
        self.obj_list.blockSignals(True)
        sel = self.canvas.selected
        first = None
        for r, b in enumerate(self.obj_boxes):
            it = self.obj_list.item(r)
            it.setSelected(b in sel)
            if b in sel and first is None:
                first = it
        if first is not None:
            self.obj_list.scrollToItem(first)
        self.obj_list.blockSignals(False)
        if len(sel) == 1:
            self.class_list.setCurrentRow(sel[0].cls)

    def on_object_list_selection(self) -> None:
        rows = sorted(self.obj_list.row(it) for it in self.obj_list.selectedItems())
        self.canvas.select([self.obj_boxes[r] for r in rows if r < len(self.obj_boxes)])

    # ============================================================= edits
    def on_canvas_edited(self, before: list) -> None:
        name = self.frame_name()
        self.frame_ann(name, self.cur_fa.width, self.cur_fa.height)
        self.seq.push_undo(name, before)
        self.seq.mark_dirty(name)
        self.after_change()

    def after_change(self) -> None:
        self.canvas.update()
        self.refresh_objects()
        self.update_frame_item(self.idx)
        self.refresh_frame_info()

    def on_box_drawn(self, b: Box) -> None:
        """Give a hand-drawn box a track ID, inheriting it from the previous frame when it overlaps."""
        used = {x.track_id for x in self.canvas.boxes if x is not b}
        if self.idx > 0:
            prev = self.seq.ann.get(self.frame_name(self.idx - 1))
            if prev:
                cands = [p for p in prev.boxes if p.track_id is not None and p.track_id not in used
                         and p.cls == b.cls and p.iou(b) >= 0.3]
                if cands:
                    b.track_id = max(cands, key=lambda p: p.iou(b)).track_id
                    return
        b.track_id = max(self.seq.next_track_id(), max((u for u in used if u is not None), default=0) + 1)

    def undo(self) -> None:
        if self.seq and self.seq.undo(self.frame_name()):
            self.canvas.set_boxes(self.cur_fa.boxes)
            self.after_change()

    def redo(self) -> None:
        if self.seq and self.seq.redo(self.frame_name()):
            self.canvas.set_boxes(self.cur_fa.boxes)
            self.after_change()

    def _replace_boxes(self, new_boxes: list[Box], select: list[Box] | None = None) -> None:
        """Apply a whole-frame change to the current frame through the undo stack."""
        before = copy.deepcopy(self.canvas.boxes)
        self.cur_fa.boxes[:] = new_boxes
        self.canvas.set_boxes(self.cur_fa.boxes)
        self.on_canvas_edited(before)
        if select is not None:
            self.canvas.select(select)

    def copy_boxes(self) -> None:
        if self.canvas.selected:
            self.clipboard = copy.deepcopy(self.canvas.selected)
            self.statusBar().showMessage(f"Copied {len(self.clipboard)} box(es)", 2000)

    def paste_boxes(self) -> None:
        if not self.clipboard or not self.seq:
            return
        used = {b.track_id for b in self.canvas.boxes}
        pasted = copy.deepcopy(self.clipboard)
        for b in pasted:
            b.clamp(self.cur_fa.width, self.cur_fa.height)
            if b.track_id in used:
                b.track_id = None
        self._replace_boxes(self.canvas.boxes + pasted, select=pasted)

    def copy_from_previous(self) -> None:
        if not self.seq or self.idx <= 0:
            return
        prev = self.seq.ann.get(self.frame_name(self.idx - 1))
        if not prev or not prev.boxes:
            self.statusBar().showMessage("Previous frame has no boxes", 3000)
            return
        cur = copy.deepcopy(self.canvas.boxes)
        used = {b.track_id for b in cur if b.track_id is not None}
        matched = match_boxes(prev.boxes, cur)
        for p, c in matched:      # overlapping boxes keep their geometry, just inherit the ID
            if c.track_id is None and p.track_id not in used:
                c.track_id = p.track_id
                used.add(p.track_id)
        matched_prev = {id(p) for p, _ in matched}
        added = []
        for p in prev.boxes:
            if id(p) not in matched_prev:
                b = copy.deepcopy(p)
                b.source, b.conf = "copy", None
                if b.track_id in used:
                    b.track_id = None
                added.append(b)
        self._replace_boxes(cur + added, select=added)
        self.statusBar().showMessage(f"Copied {len(added)} box(es) from previous frame", 3000)

    # ============================================================ box menu
    def show_box_menu(self, box: Box | None, gpos) -> None:
        if box is None:
            return
        sel = self.canvas.selected or [box]
        m = QMenu(self)
        cm = m.addMenu("Class")
        for i, (n, c) in enumerate(zip(self.classes, self.class_colors())):
            a = cm.addAction(color_icon(c), n)
            a.setCheckable(True)
            a.setChecked(all(b.cls == i for b in sel))
            a.triggered.connect(lambda _=False, i=i: self.canvas.set_class_of_selected(i))
        m.addAction(f"Delete ({len(sel)})", self.canvas.delete_selected)
        tid = box.track_id
        if tid is not None and len(sel) == 1:
            m.addSeparator()
            tm = m.addMenu("This ball in all frames")
            tcm = tm.addMenu("Change class")
            for i, (n, c) in enumerate(zip(self.classes, self.class_colors())):
                tcm.addAction(color_icon(c), n, lambda i=i: self.edit_track(tid, cls=i))
            tm.addAction("Delete from all frames", lambda: self.edit_track(tid, delete=True))
        m.exec(gpos.toPoint() if hasattr(gpos, "toPoint") else gpos)

    def edit_track(self, tid: int, cls: int | None = None, delete: bool = False) -> None:
        frames = self.seq.frames_with_track(tid)
        if delete and QMessageBox.question(
                self, "Delete ball", f"Delete this ball from {len(frames)} frame(s)?") != QMessageBox.Yes:
            return
        for name in frames:
            fa = self.seq.ann[name]
            self.seq.push_undo(name, copy.deepcopy(fa.boxes))
            if delete:
                fa.boxes[:] = [b for b in fa.boxes if b.track_id != tid]
            else:
                for b in fa.boxes:
                    if b.track_id == tid:
                        b.cls = cls
            self.seq.mark_dirty(name)
            self.update_frame_item(self.seq.frames.index(name))
        self.canvas.set_boxes(self.cur_fa.boxes)
        self.after_change()
        self.statusBar().showMessage(f"Updated this ball in {len(frames)} frame(s)", 4000)

    # ============================================================== view
    def set_mode(self, mode: str) -> None:
        self.canvas.set_mode(mode)
        self.statusBar().showMessage("Draw mode: drag to create a box" if mode == "draw"
                                     else "Select mode: click a box to select, drag to move", 2500)

    def toggle_labels(self, on: bool) -> None:
        self.canvas.show_labels = on
        self.canvas.update()

    def toggle_boxes(self, on: bool) -> None:
        self.canvas.show_boxes = on
        self.canvas.update()

    def toggle_track_color(self, on: bool) -> None:
        self.canvas.color_by_track = on
        self.canvas.update()
        self.refresh_objects()

    def show_shortcuts(self) -> None:
        html = "".join(
            f"<h3>{sec}</h3><table cellspacing=4>" +
            "".join(f"<tr><td><b>{k}</b></td><td>&nbsp;&nbsp;{v}</td></tr>" for k, v in rows) + "</table>"
            for sec, rows in SHORTCUTS)
        QMessageBox.information(self, "Keyboard shortcuts", html)

    # ============================================================ saving
    def save(self) -> None:
        if not self.seq:
            return
        try:
            self.seq.save()
        except OSError as e:
            self.statusBar().showMessage(f"Save failed: {e}", 8000)

    def closeEvent(self, e) -> None:
        self.save()
        self.settings.setValue("geometry", self.saveGeometry())
        self.settings.setValue("state", self.saveState())
        self.settings.setValue("auto_review", self.a_auto_review.isChecked())
        self.settings.setValue("carry_edits", self.a_carry.isChecked())
        self.settings.setValue("color_by_track", self.a_trackcol.isChecked())
        super().closeEvent(e)
