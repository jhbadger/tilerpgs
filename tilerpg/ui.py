"""Fonts that scale with the window, keys, taps and the gamepad."""

import glob
import queue
import struct
import sys
import threading
import time
from collections import namedtuple

from .core import ANDROID, tkfont


# ── Gamepad ──────────────────────────────────────────────────────────────────
#
# Tk knows nothing of gamepads, but on Linux (a Steam Deck included) the
# kernel's joystick devices can be read directly: 8-byte events of time,
# value, type (1 button, 2 axis) and number.  A thread reads them and hands
# them to the Tk loop through a queue.  The numbers below are those of the
# xpad driver (Xbox-style pads and Steam's virtual gamepad); edit them for
# other pads.

PAD_BUTTONS = {0: "a", 1: "b", 2: "x", 3: "y", 4: "lb", 5: "rb",
               6: "view", 7: "start",
               11: "left", 12: "right", 13: "up", 14: "down"}  # d-pad buttons
PAD_STICK = (0, 1)              # left stick x, y axes
PAD_HAT = (6, 7)                # d-pad x, y axes
PAD_DEADZONE = 16000


class Gamepad:
    def __init__(self):
        self.events = queue.Queue()
        if sys.platform.startswith("linux"):
            threading.Thread(target=self.read, daemon=True).start()

    def read(self):
        while True:
            for path in sorted(glob.glob("/dev/input/js*")):
                try:
                    with open(path, "rb") as f:
                        while True:
                            data = f.read(8)
                            if len(data) < 8:
                                break
                            _, value, kind, number = struct.unpack("IhBB",
                                                                   data)
                            if not kind & 0x80:     # skip the initial state
                                self.events.put((kind, number, value))
                except OSError:
                    pass
            time.sleep(2)                           # wait for one to appear


MONO = ("Menlo", 12)

# ── Fitting the screen ──
#
# Every font is a named font sized in pixels, so the whole window can be
# scaled to the screen: Game.fit() works out how big everything should be
# from the window's size (a phone held upright gets a taller layout) and
# set_fonts() resizes every font at once.

FONTS = {}          # (family, size, style) -> tkfont.Font
STD_FONTS = {}      # Tk's own fonts (buttons, dialogs): name -> pixels
UI = [1.0]          # how much bigger than the design everything is
PT = [1.0]          # pixels to a point, at the design size
TEXT_SIZES = (0.8, 0.9, 1.0, 1.15, 1.3, 1.5, 1.75)


def S(n):
    """A length in pixels, scaled to the screen."""
    return max(1, round(n * UI[0]))


def font_px(size):
    return -max(6, round(size * UI[0] * PT[0]))


def F(family, size, style=""):
    """A font that grows and shrinks with the window: (family, size,
    style), which the display layer turns into one of its own."""
    return (family, size, style or "")


def tkf(font):
    """F()'s font as a Tk font."""
    f = FONTS.get(font)
    if f is None:
        family, size, style = font
        f = FONTS[font] = tkfont.Font(
            family=family, size=font_px(size),
            weight="bold" if "bold" in style else "normal",
            slant="italic" if "italic" in style else "roman")
    return f


def init_fonts(root):
    PT[0] = 1.0 if ANDROID else float(root.tk.call("tk", "scaling"))
    for name in tkfont.names(root):
        if name.startswith("Tk"):
            size = int(tkfont.nametofont(name).cget("size"))
            STD_FONTS[name] = 13 if ANDROID else (
                -size if size < 0 else size * PT[0])


def set_fonts(u):
    UI[0] = u
    for (family, size, style), f in FONTS.items():
        f.configure(size=font_px(size))
    for name, px in STD_FONTS.items():
        tkfont.nametofont(name).configure(size=-max(6, round(px * u)))


MOVE_KEYS = {"Up": (0, -1), "w": (0, -1), "KP_Up": (0, -1), "KP_8": (0, -1),
             "Down": (0, 1), "s": (0, 1), "KP_Down": (0, 1), "KP_2": (0, 1),
             "Left": (-1, 0), "a": (-1, 0), "KP_Left": (-1, 0),
             "KP_4": (-1, 0), "Right": (1, 0), "d": (1, 0),
             "KP_Right": (1, 0), "KP_6": (1, 0)}
Key = namedtuple("Key", "keysym state")
Key.__doc__ = """A key press, as Tk gives it: a keysym ("Up", "KP_8", "a",
"question") and the state of the modifiers (0x04 Control, 0x08 Alt)."""
Tap = namedtuple("Tap", "x y")
Tap.__doc__ = """A tap or click on the map, in pixels from its top left."""
KIVY_KEYS = {273: "Up", 274: "Down", 276: "Left", 275: "Right",
             13: "Return", 271: "KP_Enter", 27: "Escape", 32: "space",
             9: "Tab", 8: "BackSpace", 269: "KP_Subtract", 270: "KP_Add",
             282: "F1"}
KIVY_KEYS.update({256 + n: "KP_%d" % n for n in range(10)})
KIVY_CHARS = {"+": "plus", "-": "minus", "=": "equal", "?": "question",
              "/": "slash", ".": "period", "_": "underscore"}
