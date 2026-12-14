# Ball Annotator

Manual bounding-box annotation tool for balls (like Roboflow / CVAT). No model runs anywhere: the annotator draws every ball box by hand. Each box gets a track ID, so the same ball can be followed across frames.

---

## 👩‍💻 For annotators / interns (easiest)

Copy the `annotation_tool` folder and:
- **Windows:** **double-click** `start_annotator.bat`.
- **Linux:** run `./start_annotator.sh` in a terminal.

The first time, it sets itself up (Linux: a separate environment `.venv-annotator/`; Windows: a `--user` install into the system's normal 64-bit Python) and installs only `PySide6-Essentials` (~80 MB). After that the app opens directly every time. No GPU, torch or model needed.

Only these need to be present beforehand (the launcher tells you if they are missing):
- **Windows:** Python 3.10+ ([python.org](https://www.python.org/downloads/), tick "Add python.exe to PATH" during install).
- **Linux (Ubuntu):** `sudo apt install python3-venv libxcb-cursor0`, only once.

> When copying the folder to another system, do **not** copy `.venv-annotator/`. It is created on each system by itself.

---

## 🚀 How to run (developer)

```bash
source ../venv/bin/activate          # the project root venv
pip install -r requirements.txt      # first time only (PySide6, plus opencv for viewer.py)
python main.py                       # or:
python main.py "../dataset/Extracted frames 25th Sep door view"
```

The folder can contain images directly, or be a folder with one sub-folder per video (like `hiv00000/`, `hiv00001/` …). In the second case, switch videos from the **Sequence** dropdown in the toolbar. It also shows the `[reviewed/total]` progress.

[requirements.txt](requirements.txt) also installs OpenCV for the read-only [viewer.py](viewer.py). For annotators the launcher above is enough.

**Linux:** if you get the error `Could not load the Qt platform plugin "xcb"`, run `sudo apt install libxcb-cursor0`.

### 🪟 Setup on Windows
The code runs on both Linux and Windows. Only the setup is a little different:

```powershell
cd annotation_tool
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
python main.py "D:\dataset\Extracted frames 25th Sep door view"
```

- Python itself has to be installed yourself: **Python 3.10+** (tick "Add to PATH" during install).
- A `ball_annotations.json` made on Linux also opens on Windows, because it stores only the frame names, not the full path. Copy the folder and continue working from there.

---

## 🖥️ Parts of the GUI

| Part | Purpose |
|---|---|
| **Left toolbar** | Select / Draw mode, zoom, show or hide labels / boxes, colour by track, undo / redo / delete |
| **Top toolbar** | Open folder, Sequence, Prev / Next, Next unreviewed, Save, Delete frame |
| **Canvas** | Image, zoom and pan, draw / select / move / resize boxes |
| **Classes panel** | Pick a class (`1`–`9`), add or rename a class |
| **Objects panel** | Boxes of the current frame (class, `auto` + confidence or `manual`). Selecting in the list also selects on the canvas |
| **Frames panel** | `✔` reviewed, `●` annotated but not reviewed yet, `○` empty. Click to go to that frame |
| **Bottom timeline** | Slider, frame number, Reviewed checkbox |

Boxes from older auto-labelled files are shown **dashed** until the frame is reviewed. A selected box gets handles and the other boxes are dimmed. Only the class name is written above a box. Each ball has its own colour (switch to the class colour with `K`). Track IDs are saved in the JSON, but are not shown in the app.

---

## ⌨️ Shortcuts  (`F1` in the app)

| Key | Action |
|---|---|
| `V` / `W` (or `B`) | Select mode / Draw box mode |
| Click box | Select + highlight |
| Ctrl/Shift + click | Add to or remove from the selection |
| Drag on empty space | When zoomed in, moves the frame around (pan); when not zoomed, or with `Ctrl`/`Shift` held, selects several boxes with a rubber band |
| Click on empty space / `Esc` | Deselect all |
| Drag box or handle | Move / resize |
| `Ctrl` + arrow keys (`Shift` = 10px) | Nudge the selected box slightly |
| `Delete` / `Backspace` | Delete selected boxes |
| `1`–`9` | Pick a class (also applied to selected boxes) |
| Right-click / double-click box | Menu: class, delete, "This ball in all frames" (change class / delete from all frames) |
| `Ctrl+A`, `Ctrl+C`, `Ctrl+V` | Select all, copy, paste |
| `C` | Copy the boxes of the previous frame |
| `Ctrl+Z` / `Ctrl+Y` | Undo / redo |
| `D` / `→` | Next frame: this frame is marked **reviewed** and its label is saved |
| `A` / `←` | Previous frame (not marked reviewed) |
| `N` | Next unreviewed frame |
| `R` | Reviewed on / off |
| `Ctrl+Delete` | **Delete this frame** (the image goes to the `_deleted/` folder, the label and JSON entry are removed) |
| Mouse wheel, drag empty space (when zoomed) / `Space`+drag, `F` | Zoom, pan, fit |
| `L` / `H` / `K` | Labels / boxes / colour by track |

---

## 🔁 Workflow

1. Open a sequence.
2. Press `W` and draw a box around each ball. To fix a box's size, drag its handles; delete a wrong box with `Delete`. `C` copies the previous frame's boxes when the ball barely moved.
3. If a frame is useless (blurry, black screen, duplicate), remove it from the dataset with `Ctrl+Delete`.
4. Press `D` / `→`. On moving to the next frame, this frame is marked **reviewed** and its label is saved (this can be turned off in the Go menu).

**Boxes of the previous frame carried into the next one (automatic):** if the next frame is unreviewed and looks ≥90% the same as the previous (reviewed) frame, your boxes from the previous frame are carried over (with the same ID / class) wherever the ball is still there.

The status bar says what happened. `Ctrl+Z` undoes it. It can be turned off in the Go menu with "Carry edits to the next frame…".

To restore a deleted frame, move the image from `_deleted/` back into the video folder. Its boxes do not come back; that frame has to be annotated from scratch.

---

## 💾 Output (inside each sequence folder)

```
hiv00000/
├── frame_000000.jpg …
├── ball_annotations.json   # main data: boxes, track IDs, reviewed status
└── ball_labels/
    └── frame_000000.txt  # YOLO format: cls cx cy w h (normalized), ONLY for reviewed frames
```

- Ball annotations use their own files (`ball_annotations.json`, `ball_labels/`), so a folder that also has person annotations (`annotations.json`, `labels/`) can be opened safely: the person files are never read or changed.
- Auto-save happens every 10 seconds, on frame change and when the app is closed. You can also save yourself with `Ctrl+S`.
- **Label `.txt` files are created only for reviewed frames.** If you make a frame unreviewed (`R`), its `.txt` is deleted. This way `ball_labels/` contains only checked data, which can go straight into training.
- Review a frame even if it has no ball. An empty `.txt` file is created for it (negative sample).
- Classes are in [classes.txt](classes.txt). They can be added / renamed from the app. To delete a class, edit the file yourself, but keep in mind that the indexes of the classes after it will change.
