#!/usr/bin/env bash
# Ball Annotator launcher (Linux). Sets itself up on the first run, then opens the app.
#   ./start_annotator.sh            or   ./start_annotator.sh "/path/to/frames folder"
set -e
cd "$(dirname "$0")"
VENV=.venv-annotator

if [ ! -x "$VENV/bin/python" ]; then
    echo "[setup] First-time setup (only once, ~80 MB download)..."
    if ! command -v python3 >/dev/null; then
        echo "Python 3 not found. Install it:  sudo apt install python3 python3-venv"
        exit 1
    fi
    if ! python3 -m venv "$VENV" >/dev/null 2>&1; then
        rm -rf "$VENV"
        echo "Python venv module not found. Install it:  sudo apt install python3-venv"
        exit 1
    fi
    "$VENV/bin/python" -m pip install --upgrade pip -q
    if ! "$VENV/bin/python" -m pip install -r requirements-annotator.txt; then
        rm -rf "$VENV"
        echo "Install failed. Check your internet connection and run again."
        exit 1
    fi
    echo "[setup] Done."
fi

# Qt 6.5+ on X11 needs a system library that pip does not provide
if [ -z "$WAYLAND_DISPLAY" ] && [ -z "$QT_QPA_PLATFORM" ] && \
   ! ldconfig -p 2>/dev/null | grep -q "libxcb-cursor.so.0"; then
    echo "Qt needs a system library (only once):  sudo apt install libxcb-cursor0"
    exit 1
fi

exec "$VENV/bin/python" main.py "$@"
