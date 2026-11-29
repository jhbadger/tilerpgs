"""Odds and ends every part of the engine uses."""

import base64
import json
import os
import sys
import tempfile
import zlib
try:
    import tkinter as tk
    from tkinter import font as tkfont
except ImportError:                 # a Python with only Kivy
    tk = tkfont = None

from . import G


ANDROID = hasattr(sys, "getandroidapilevel") or "ANDROID_ROOT" in os.environ


def home_dir():
    """Where the save and the music cache go: your home folder, or, if
    that can't be written to (as may be so in the Android app built with
    --build-android), the app's own private folder."""
    home = os.path.expanduser("~")
    if home != "~" and os.access(home, os.W_OK):
        return home
    for d in (os.environ.get("ANDROID_PRIVATE"), os.getcwd(),
              tempfile.gettempdir()):
        if d and os.access(d, os.W_OK):
            return d
    return home


HOME_DIR = home_dir()
DIRS = ((0, -1), (0, 1), (-1, 0), (1, 0))
MAX_ZOOM = 6


def blank(w, h, tile):
    return [[tile] * w for _ in range(h)]


def load_saved():
    try:
        with open(G.SAVE_FILE) as f:
            return json.load(f)
    except (OSError, ValueError):
        return {}


def pack_bits(b):
    return base64.b64encode(zlib.compress(bytes(b))).decode()


def unpack_bits(s, n):
    b = bytearray(zlib.decompress(base64.b64decode(s)))
    if len(b) != n:
        raise ValueError("bad map")
    return b


def cap(s):
    return s[:1].upper() + s[1:]


def wrap(text, width):
    out, line = [], ""
    for word in text.split():
        if line and len(line) + 1 + len(word) > width:
            out.append(line)
            line = "  " + word if text.startswith("  ") else word
        else:
            line = (line + " " + word) if line else word
    if line:
        out.append(line)
    return out


def compass(dx, dy):
    ns = "north" if dy < 0 else "south" if dy > 0 else ""
    ew = "west" if dx < 0 else "east" if dx > 0 else ""
    if abs(dy) > 2 * abs(dx):
        ew = ""
    elif abs(dx) > 2 * abs(dy):
        ns = ""
    return "-".join(s for s in (ns, ew) if s) or "here"


def where(frm, to):
    return "to the " + compass(to[0] - frm[0], to[1] - frm[1])


def inside_poly(x, y, pts):
    n, inside = len(pts), False
    for i in range(n):
        x0, y0 = pts[i]
        x1, y1 = pts[(i + 1) % n]
        if (y0 > y) != (y1 > y) and x < x0 + (y - y0) * (x1 - x0) / (y1 - y0):
            inside = not inside
    return inside
