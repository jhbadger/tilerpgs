"""Helpers for a dress-up doll: a figure 40 pixels wide, drawn in code.

A game draws its doll as layers, each a dict {(x, y): colour}, from the
back (the hair behind her) to the front (the hair over her face, a hat),
and composite() stacks them, shades each layer at its own edges and puts a
dark outline round the lot.  The figure's coordinates are fixed: the head
is centred on x 20 (the figure is symmetric about 19.5), the eyes at x 16
and 22, rows 12 to 14, the mouth at x 19 and 20 on row 17; the neck runs
from row 19, the torso from 23 to 44, the arms from 24 to 45, the legs
from 45 to 59 and the feet on 60 and 61.  A game whose doll needs room
over her head (for ears, say) draws it some rows down: see composite's
top.

What she looks like, her hair, her face and what she wears, is the game's
own; what's here are the shapes the clothes are cut to.
"""

from tilerpg.art import shade
from tilerpg.core import DIRS

DW = 40                     # the doll's width
OUTLINE = "#2a1e2e"         # round her, and her lashes

# Half the width of her torso, for a frame and build: at the neck (row
# 23), the shoulders (24-26), the chest (27-31), the waist (32-35), over
# the hips (36-38) and the hips (39-44).
TORSOS = {("F", "Petite"): (5, 7, 6, 5, 5, 6),
          ("F", "Athletic"): (6, 8, 7, 6, 6, 7),
          ("F", "Curvy"): (6, 8, 8, 5, 7, 8),
          ("F", "Statuesque"): (6, 8, 7, 5, 6, 7),
          ("M", "Petite"): (6, 7, 7, 6, 6, 6),
          ("M", "Athletic"): (6, 8, 8, 7, 6, 6),
          ("M", "Curvy"): (6, 8, 8, 7, 7, 7),
          ("M", "Statuesque"): (7, 8, 8, 7, 7, 7)}


def ellipse(cx, cy, rx, ry):
    """The pixels whose centres are inside an ellipse."""
    return {(x, y) for y in range(int(cy - ry) - 1, int(cy + ry) + 2)
            for x in range(int(cx - rx) - 1, int(cx + rx) + 2)
            if ((x + 0.5 - cx) / rx) ** 2 + ((y + 0.5 - cy) / ry) ** 2 <= 1}


def flare(y0, y1, w0, w1, cx=20):
    """A skirt: from half-width w0 at row y0 to w1 at y1."""
    out = set()
    for y in range(y0, y1 + 1):
        t = (y - y0) / max(1, y1 - y0)
        w = round(w0 + (w1 - w0) * t)
        for x in range(cx - w, cx + w):
            out.add((x, y))
    return out


def legs(y0, y1, grow=0):
    """Both legs, between rows y0 and y1 (45 to 59 at most)."""
    out = set()
    for y in range(max(45, y0), min(59, y1) + 1):
        w = 4 if y < 52 else 3
        for x in range(19 - w - grow, 19 + grow):
            out.add((x, y))
        for x in range(21 - grow, 21 + w + grow):
            out.add((x, y))
    return out


def mirror(qs):
    """Pixels, and their reflection on the other side of her."""
    return set(qs) | {(DW - 1 - x, y) for x, y in qs}


class Figure:
    """Her shape: the torso's half-widths (a TORSOS value), and the arms
    that hang beside it."""

    def __init__(self, prof=TORSOS[("F", "Statuesque")]):
        self.prof = prof

    def half(self, y):
        n, s, c, w, u, h = self.prof
        return (0 if y < 23 or y > 44 else n if y == 23 else s if y <= 26
                else c if y <= 31 else w if y <= 35 else u if y <= 38
                else h)

    def torso(self, y0, y1, grow=0, cx=20):
        out = set()
        for y in range(y0, y1 + 1):
            w = self.half(y)
            if w:
                for x in range(cx - w - grow, cx + w + grow):
                    out.add((x, y))
        return out

    def arm(self, side, y0, y1, grow=0):
        """An arm (side -1 her right, on the left; 1 the other), between
        rows y0 and y1."""
        s = self.prof[1]
        out = set()
        for y in range(max(24, y0), min(45, y1) + 1):
            x0 = 20 - s - (2 if y < 31 else 3)
            for x in range(x0 - grow, x0 + 3 + grow):
                out.add((x if side < 0 else DW - 1 - x, y))
        return out

    def arms(self, y0, y1, grow=0):
        return self.arm(-1, y0, y1, grow) | self.arm(1, y0, y1, grow)


def composite(layers, height, plain=(), top=0, skin=None):
    """The doll: height rows of DW colours (None for clear).  layers is
    [(name, {(x, y): colour}), ...] from the back; a layer whose name is
    in plain isn't shaded at its edges.  The figure is drawn top rows
    down, and a colour of "_skin" is skin."""
    grid = [[None] * DW for _ in range(height)]
    for name, px in layers:
        for (x, y), c in px.items():
            gy = y + top
            if not (0 <= x < DW and 0 <= gy < height):
                continue
            if c == "_skin":
                c = skin
            edge = name not in plain and \
                any((x + dx, y + dy) not in px for dx, dy in DIRS)
            grid[gy][x] = shade(c, 0.78) if edge else c
    out = [row[:] for row in grid]
    for y in range(height):
        for x in range(DW):
            if grid[y][x] is None and any(
                    0 <= x + dx < DW and 0 <= y + dy < height and
                    grid[y + dy][x + dx] is not None for dx, dy in DIRS):
                out[y][x] = OUTLINE
    return out


def on_background(rows, bg):
    """The doll with bg wherever she's clear."""
    return [[c or bg for c in row] for row in rows]
