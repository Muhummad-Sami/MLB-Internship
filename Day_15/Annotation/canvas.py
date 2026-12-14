"""Image canvas: zoom/pan, draw, select, move, resize and delete bounding boxes."""
from __future__ import annotations

import copy

from PySide6.QtCore import QPointF, QRectF, Qt, Signal
from PySide6.QtGui import QColor, QCursor, QFont, QPainter, QPen, QPixmap
from PySide6.QtWidgets import QWidget

from store import Box, model_tag

HANDLE_PX = 7        # handle half-size on screen
MIN_BOX_PX = 4       # smaller drawn boxes (image px) are discarded
LEFT_HANDLES, RIGHT_HANDLES = {0, 6, 7}, {2, 3, 4}
TOP_HANDLES, BOTTOM_HANDLES = {0, 1, 2}, {4, 5, 6}
HANDLE_CURSORS = [Qt.SizeFDiagCursor, Qt.SizeVerCursor, Qt.SizeBDiagCursor, Qt.SizeHorCursor,
                  Qt.SizeFDiagCursor, Qt.SizeVerCursor, Qt.SizeBDiagCursor, Qt.SizeHorCursor]


def track_color(track_id: int) -> QColor:
    """Distinct colour per track: golden-angle hue steps, alternating saturation/brightness."""
    hue = int(track_id * 137.508) % 360
    sat = (255, 170, 220)[track_id % 3]
    val = (255, 215)[(track_id // 3) % 2]
    return QColor.fromHsv(hue, sat, val)


class Canvas(QWidget):
    selectionChanged = Signal()
    # emitted after every committed edit with the box list as it was before it
    edited = Signal(list)
    boxDrawn = Signal(object)
    contextRequested = Signal(object, QPointF)  # Box under cursor (or None), global pos
    cursorMoved = Signal(float, float)

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setMouseTracking(True)
        self.setFocusPolicy(Qt.StrongFocus)
        self.setMinimumSize(400, 300)

        self.pixmap: QPixmap | None = None
        self.boxes: list[Box] = []
        self.selected: list[Box] = []
        self.hover: Box | None = None
        self.class_names: list[str] = []
        self.class_colors: list[QColor] = []
        self.current_class = 0
        self.mode = "select"          # select | draw
        self.show_labels = True
        self.show_boxes = True
        self.color_by_track = False
        self.frame_reviewed = False   # auto boxes are drawn dashed until the frame is reviewed

        self.scale = 1.0
        self.offset = QPointF(0, 0)
        self._drag: str | None = None  # draw | move | resize | rubber | pan
        self._press_img = QPointF()
        self._press_widget = QPointF()
        self._cursor_img: QPointF | None = None
        self._before: list[Box] | None = None
        self._orig: list[tuple[float, float, float, float]] = []
        self._handle = -1
        self._resize_box: Box | None = None
        self._draw_box: Box | None = None
        self._space = False

    # ------------------------------------------------------------- setup
    def set_image(self, pixmap: QPixmap, boxes: list[Box], keep_view: bool = False) -> None:
        same_size = self.pixmap is not None and self.pixmap.size() == pixmap.size()
        self.pixmap = pixmap
        self.boxes = boxes
        self.selected = []
        self.hover = None
        self._drag = None
        if not (keep_view and same_size):
            self.fit()
        self.selectionChanged.emit()
        self.update()

    def set_boxes(self, boxes: list[Box]) -> None:
        self.boxes = boxes
        self.selected = [b for b in self.selected if b in boxes]
        if self.hover not in boxes:
            self.hover = None
        self.selectionChanged.emit()
        self.update()

    def set_classes(self, names: list[str], colors: list[QColor]) -> None:
        self.class_names, self.class_colors = names, colors
        self.update()

    def set_mode(self, mode: str) -> None:
        self.mode = mode
        self._update_cursor(None)
        self.update()

    @property
    def img_w(self) -> int:
        return self.pixmap.width() if self.pixmap else 1

    @property
    def img_h(self) -> int:
        return self.pixmap.height() if self.pixmap else 1

    # --------------------------------------------------------- transform
    def fit(self) -> None:
        if not self.pixmap:
            return
        self.scale = min(self.width() / self.img_w, self.height() / self.img_h) * 0.98
        self.offset = QPointF((self.width() - self.img_w * self.scale) / 2,
                              (self.height() - self.img_h * self.scale) / 2)
        self.update()

    def zoom(self, factor: float, anchor: QPointF | None = None) -> None:
        anchor = anchor or QPointF(self.width() / 2, self.height() / 2)
        img = self.to_img(anchor)
        self.scale = min(max(self.scale * factor, 0.05), 40.0)
        self.offset = anchor - img * self.scale
        self.update()

    def zoomed_in(self) -> bool:
        """The image is bigger than the canvas: part of it is outside, so dragging it around makes sense."""
        return self.img_w * self.scale > self.width() + 1 or self.img_h * self.scale > self.height() + 1

    def to_img(self, p: QPointF) -> QPointF:
        return (p - self.offset) / self.scale

    def to_widget(self, p: QPointF) -> QPointF:
        return p * self.scale + self.offset

    def box_rect(self, b: Box) -> QRectF:
        return QRectF(self.to_widget(QPointF(b.x1, b.y1)), self.to_widget(QPointF(b.x2, b.y2)))

    def _clamp_img(self, p: QPointF) -> QPointF:
        return QPointF(min(max(p.x(), 0), self.img_w), min(max(p.y(), 0), self.img_h))

    # ---------------------------------------------------------- hit test
    def _handles(self, b: Box) -> list[QPointF]:
        r = self.box_rect(b)
        cx, cy = r.center().x(), r.center().y()
        return [r.topLeft(), QPointF(cx, r.top()), r.topRight(), QPointF(r.right(), cy),
                r.bottomRight(), QPointF(cx, r.bottom()), r.bottomLeft(), QPointF(r.left(), cy)]

    def _handle_at(self, pos: QPointF) -> tuple[Box | None, int]:
        for b in reversed(self.selected):
            for i, h in enumerate(self._handles(b)):
                if abs(h.x() - pos.x()) <= HANDLE_PX + 2 and abs(h.y() - pos.y()) <= HANDLE_PX + 2:
                    return b, i
        return None, -1

    def box_at(self, pos: QPointF) -> Box | None:
        """Smallest box under the point, so nested/overlapping boxes stay reachable."""
        p = self.to_img(pos)
        hits = [b for b in self.boxes if b.contains(p.x(), p.y())]
        return min(hits, key=lambda b: b.area) if hits else None

    # --------------------------------------------------------- selection
    def select(self, boxes: list[Box]) -> None:
        self.selected = [b for b in boxes if b in self.boxes]
        self.selectionChanged.emit()
        self.update()

    def clear_selection(self) -> None:
        if self.selected:
            self.select([])

    def select_all(self) -> None:
        self.select(list(self.boxes))

    # ------------------------------------------------------------- edits
    def _begin_edit(self) -> None:
        self._before = copy.deepcopy(self.boxes)

    def _commit_edit(self) -> None:
        if self._before is not None:
            self.edited.emit(self._before)
        self._before = None

    def delete_selected(self) -> None:
        if not self.selected:
            return
        self._begin_edit()
        doomed = self.selected
        self.boxes[:] = [b for b in self.boxes if b not in doomed]
        self.selected = []
        self.hover = None
        self._commit_edit()
        self.selectionChanged.emit()
        self.update()

    def set_class_of_selected(self, cls: int) -> None:
        targets = [b for b in self.selected if b.cls != cls]
        if not targets:
            return
        self._begin_edit()
        for b in targets:
            b.cls = cls
        self._commit_edit()
        self.update()

    def nudge(self, dx: float, dy: float) -> None:
        if not self.selected:
            return
        self._begin_edit()
        dx, dy = self._clamp_delta(self.selected, [(b.x1, b.y1, b.x2, b.y2) for b in self.selected], dx, dy)
        for b in self.selected:
            b.x1 += dx; b.x2 += dx; b.y1 += dy; b.y2 += dy
        self._commit_edit()
        self.update()

    def _clamp_delta(self, boxes, origs, dx, dy):
        minx = min(o[0] for o in origs); maxx = max(o[2] for o in origs)
        miny = min(o[1] for o in origs); maxy = max(o[3] for o in origs)
        dx = min(max(dx, -minx), self.img_w - maxx)
        dy = min(max(dy, -miny), self.img_h - maxy)
        return dx, dy

    # ------------------------------------------------------------- mouse
    def mousePressEvent(self, e):
        if not self.pixmap:
            return
        self.setFocus()
        pos = e.position()
        self._press_widget = pos
        self._press_img = self.to_img(pos)

        if e.button() == Qt.MiddleButton or (e.button() == Qt.LeftButton and self._space):
            self._drag = "pan"
            self.setCursor(Qt.ClosedHandCursor)
            return
        if e.button() == Qt.RightButton:
            b = self.box_at(pos)
            if b is not None and b not in self.selected:
                self.select([b])
            self.contextRequested.emit(b, e.globalPosition())
            return
        if e.button() != Qt.LeftButton:
            return

        hb, hi = self._handle_at(pos)
        if hb is not None:                       # resize works in both modes
            self._begin_edit()
            self._drag, self._handle, self._resize_box = "resize", hi, hb
            self._orig = [(hb.x1, hb.y1, hb.x2, hb.y2)]
            return

        if self.mode == "draw":
            p = self._clamp_img(self._press_img)
            self._draw_box = Box(p.x(), p.y(), p.x(), p.y(), self.current_class)
            self._drag = "draw"
            if self.selected:
                self.select([])
            return

        b = self.box_at(pos)
        additive = bool(e.modifiers() & (Qt.ControlModifier | Qt.ShiftModifier))
        if b is not None:
            if additive:
                self.select([x for x in self.selected if x is not b] if b in self.selected
                            else self.selected + [b])
                return
            if b not in self.selected:
                self.select([b])
            self._begin_edit()
            self._drag = "move"
            self._orig = [(x.x1, x.y1, x.x2, x.y2) for x in self.selected]
            return

        # clicked outside every box: zoomed in -> drag the image (pan); otherwise / with Ctrl or Shift a
        # rubber-band selection. A click without dragging still deselects all.
        if not additive:
            self.clear_selection()
        if not additive and self.zoomed_in():
            self._drag = "pan"
            self.setCursor(Qt.ClosedHandCursor)
            return
        self._drag = "rubber"

    def mouseMoveEvent(self, e):
        if not self.pixmap:
            return
        pos = e.position()
        img = self.to_img(pos)
        self._cursor_img = img
        self.cursorMoved.emit(img.x(), img.y())
        d = img - self._press_img

        if self._drag == "pan":
            self.offset += pos - self._press_widget
            self._press_widget = pos
        elif self._drag == "draw":
            p = self._clamp_img(img)
            self._draw_box.x2, self._draw_box.y2 = p.x(), p.y()
        elif self._drag == "move":
            dx, dy = self._clamp_delta(self.selected, self._orig, d.x(), d.y())
            for b, (x1, y1, x2, y2) in zip(self.selected, self._orig):
                b.x1, b.y1, b.x2, b.y2 = x1 + dx, y1 + dy, x2 + dx, y2 + dy
        elif self._drag == "resize":
            x1, y1, x2, y2 = self._orig[0]
            if self._handle in LEFT_HANDLES: x1 += d.x()
            if self._handle in RIGHT_HANDLES: x2 += d.x()
            if self._handle in TOP_HANDLES: y1 += d.y()
            if self._handle in BOTTOM_HANDLES: y2 += d.y()
            b = self._resize_box
            b.x1, b.y1, b.x2, b.y2 = x1, y1, x2, y2
            b.normalize().clamp(self.img_w, self.img_h)
        else:
            new_hover = None if self._drag else self.box_at(pos)
            if new_hover is not self.hover:
                self.hover = new_hover
            self._update_cursor(pos)
        self.update()

    def mouseReleaseEvent(self, e):
        drag, self._drag = self._drag, None
        if drag == "pan":
            self._update_cursor(e.position())
        elif drag == "draw":
            b = self._draw_box.normalize()
            self._draw_box = None
            if b.w >= MIN_BOX_PX and b.h >= MIN_BOX_PX:
                self._begin_edit()
                self.boxes.append(b)
                self.boxDrawn.emit(b)       # lets the window assign a track ID first
                self._commit_edit()
                self.select([b])
        elif drag in ("move", "resize"):
            changed = any((b.x1, b.y1, b.x2, b.y2) != o for b, o in
                          zip(self.selected if drag == "move" else [self._resize_box], self._orig))
            if changed:
                self._commit_edit()
            self._before = None
            self._resize_box = None
        elif drag == "rubber":
            r = QRectF(self._press_img, self.to_img(e.position())).normalized()
            if r.width() * self.scale > 3 and r.height() * self.scale > 3:
                inside = [b for b in self.boxes if r.contains(QRectF(b.x1, b.y1, b.w, b.h))]
                extra = self.selected if e.modifiers() & (Qt.ControlModifier | Qt.ShiftModifier) else []
                self.select(extra + [b for b in inside if b not in extra])
        self.update()

    def mouseDoubleClickEvent(self, e):
        b = self.box_at(e.position())
        if b is not None:
            self.select([b])
            self.contextRequested.emit(b, e.globalPosition())

    def wheelEvent(self, e):
        if not self.pixmap:
            return
        self.zoom(1.15 if e.angleDelta().y() > 0 else 1 / 1.15, e.position())

    def leaveEvent(self, e):
        self._cursor_img = None
        self.hover = None
        self.update()

    def resizeEvent(self, e):
        if self.pixmap and self._drag is None:
            self.fit()

    def _update_cursor(self, pos: QPointF | None) -> None:
        if self._space:
            self.setCursor(Qt.OpenHandCursor)
            return
        if pos is not None:
            _, hi = self._handle_at(pos)
            if hi >= 0:
                self.setCursor(HANDLE_CURSORS[hi])
                return
        if self.mode == "draw":
            self.setCursor(Qt.CrossCursor)
        elif pos is not None and self.box_at(pos) is not None:
            self.setCursor(Qt.SizeAllCursor)
        elif self.zoomed_in():
            self.setCursor(Qt.OpenHandCursor)         # left drag on empty space pans
        else:
            self.setCursor(Qt.ArrowCursor)

    # -------------------------------------------------------------- keys
    def keyPressEvent(self, e):
        k = e.key()
        step = 10 if e.modifiers() & Qt.ShiftModifier else 1
        if k == Qt.Key_Space and not e.isAutoRepeat():
            self._space = True
            self._update_cursor(None)
        elif k in (Qt.Key_Delete, Qt.Key_Backspace):
            self.delete_selected()
        elif k == Qt.Key_Escape:
            if self._drag == "draw":
                self._drag, self._draw_box = None, None
                self.update()
            else:
                self.clear_selection()
        elif e.modifiers() & Qt.ControlModifier and self.selected and k in (
                Qt.Key_Left, Qt.Key_Right, Qt.Key_Up, Qt.Key_Down):
            # plain arrows switch frames, so nudging uses Ctrl (+Shift for 10px)
            dx = {Qt.Key_Left: -step, Qt.Key_Right: step}.get(k, 0)
            dy = {Qt.Key_Up: -step, Qt.Key_Down: step}.get(k, 0)
            self.nudge(dx, dy)
        else:
            super().keyPressEvent(e)

    def keyReleaseEvent(self, e):
        if e.key() == Qt.Key_Space and not e.isAutoRepeat():
            self._space = False
            self._update_cursor(QPointF(self.mapFromGlobal(QCursor.pos())))
        else:
            super().keyReleaseEvent(e)

    # ------------------------------------------------------------- paint
    def color_for(self, b: Box) -> QColor:
        if self.color_by_track and b.track_id is not None:
            return track_color(b.track_id)
        if 0 <= b.cls < len(self.class_colors):
            return self.class_colors[b.cls]
        return QColor(200, 200, 200)

    def class_name(self, cls: int) -> str:
        return self.class_names[cls] if 0 <= cls < len(self.class_names) else f"cls{cls}"

    def label_for(self, b: Box) -> str:
        """Box tag text: the class name, plus the detector tag for boxes from older auto-labelled files."""
        tag = model_tag(b.source)
        return f"{self.class_name(b.cls)} {tag}" if tag else self.class_name(b.cls)

    def paintEvent(self, e):
        p = QPainter(self)
        p.fillRect(self.rect(), QColor(32, 33, 36))
        if not self.pixmap:
            p.setPen(QColor(160, 160, 160))
            p.drawText(self.rect(), Qt.AlignCenter, "Open a frames folder  (Ctrl+O)")
            return
        p.setRenderHint(QPainter.SmoothPixmapTransform, self.scale < 2)
        p.drawPixmap(QRectF(self.offset.x(), self.offset.y(), self.img_w * self.scale,
                            self.img_h * self.scale), self.pixmap, QRectF(self.pixmap.rect()))
        p.setRenderHint(QPainter.Antialiasing)

        if self.show_boxes:
            dim = bool(self.selected)
            font = QFont(self.font()); font.setPointSize(9); font.setBold(True)
            p.setFont(font)
            # draw unselected first so the selection sits on top
            for b in sorted(self.boxes, key=lambda b: (b in self.selected, b is self.hover)):
                self._paint_box(p, b, b in self.selected, b is self.hover, dim)

        if self._draw_box is not None:
            c = QColor(self.class_colors[self.current_class]) if self.class_colors else QColor("yellow")
            p.setPen(QPen(c, 2, Qt.DashLine))
            fill = QColor(c); fill.setAlpha(40)
            p.setBrush(fill)
            p.drawRect(self.box_rect(copy.copy(self._draw_box).normalize()))

        if self._drag == "rubber" and self._cursor_img is not None:
            p.setPen(QPen(QColor(90, 160, 255), 1, Qt.DashLine))
            p.setBrush(QColor(90, 160, 255, 30))
            p.drawRect(QRectF(self.to_widget(self._press_img), self.to_widget(self._cursor_img)))

        # crosshair guide lines while in draw mode
        if self.mode == "draw" and self._cursor_img is not None and self._drag in (None, "draw"):
            c = self._clamp_img(self._cursor_img)
            w = self.to_widget(c)
            tl, br = self.to_widget(QPointF(0, 0)), self.to_widget(QPointF(self.img_w, self.img_h))
            p.setPen(QPen(QColor(255, 255, 255, 160), 1, Qt.DashLine))
            p.drawLine(QPointF(tl.x(), w.y()), QPointF(br.x(), w.y()))
            p.drawLine(QPointF(w.x(), tl.y()), QPointF(w.x(), br.y()))

    def _paint_box(self, p: QPainter, b: Box, selected: bool, hovered: bool, dim: bool) -> None:
        c = QColor(self.color_for(b))
        r = self.box_rect(b)
        if dim and not selected and not hovered:
            c.setAlpha(110)
        fill = QColor(c)
        fill.setAlpha(70 if selected else 35 if hovered else 0)
        pen = QPen(c, 3 if selected else 2.5 if hovered else 2)
        if b.source != "manual" and not self.frame_reviewed and not selected:
            pen.setStyle(Qt.DashLine)   # auto boxes (older auto-labelled files) are dashed until reviewed
        p.setPen(pen)
        p.setBrush(fill)
        p.drawRect(r)

        text = self.label_for(b)
        if text and (self.show_labels or selected or hovered):
            fm = p.fontMetrics()
            tw, th = fm.horizontalAdvance(text) + 8, fm.height() + 2
            top = r.top() - th if r.top() - th >= 0 else r.top()
            tag = QRectF(r.left() - 1, top, tw, th)
            bg = QColor(c); bg.setAlpha(230 if not dim or selected or hovered else 120)
            p.fillRect(tag, bg)
            p.setPen(QColor(0, 0, 0) if bg.lightness() > 140 else QColor(255, 255, 255))
            p.drawText(tag, Qt.AlignCenter, text)

        if selected:
            p.setPen(QPen(c.darker(150), 1.5))
            p.setBrush(QColor(255, 255, 255))
            for h in self._handles(b):
                p.drawRect(QRectF(h.x() - HANDLE_PX / 2 - 1, h.y() - HANDLE_PX / 2 - 1,
                                  HANDLE_PX + 2, HANDLE_PX + 2))
