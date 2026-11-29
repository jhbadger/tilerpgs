"""The display layer in Kivy, for Android."""

import base64
import os
import tempfile
import time

from . import G
from .core import ANDROID
from .tiles import make_tile_rgba
from .ui import F, Key, KIVY_CHARS, KIVY_KEYS, MONO, S, Tap, UI


# ── The display layer, in Kivy ──────────────────────────────────────────────
# The same shell and screen again, for Kivy: run with --kivy (or
# MISKATONIC_UI=kivy, for Miskatonic) where Kivy is installed; a Python
# without Tk (the Android app --build-android makes) uses Kivy by itself.
# Kivy is only looked for when asked, and by names put together at run
# time, as for the mixer: Pydroid picks how to run a script from what it
# imports, and the game itself must still start with Tk.  Kivy counts in
# real pixels from the bottom left; these classes turn that into the map's
# pixels from its top left.

KV = {}             # Kivy's parts, once loaded


def load_kivy(width=980, height=720):
    """Kivy's classes, by name; the first call opens the window."""
    if KV:
        return KV
    os.environ.setdefault("KIVY_NO_ARGS", "1")      # --kivy is ours
    os.environ.setdefault("KIVY_NO_CONSOLELOG", "1")
    import importlib
    k = "ki" + "vy"

    def part(module, *names):
        mod = importlib.import_module(k + module)
        for n in names:
            KV[n] = getattr(mod, n)
    config = importlib.import_module(k + ".config").Config
    config.set("kivy", "exit_on_escape", "0")       # Escape and Back: ours
    config.set("kivy", "log_level", "warning")
    # A touch can come twice, from the touch screen and again as a mouse:
    # on a phone there's no mouse to want, and elsewhere the mouse gives
    # way while the touch screen is in use.
    if ANDROID:
        config.remove_option("input", "mouse")
    else:
        config.set("input", "mouse",
                   "mouse,disable_multitouch,disable_on_activity")
    config.set("graphics", "width", str(width))
    config.set("graphics", "height", str(height))
    part(".core.window", "Window")
    part(".app", "App")
    part(".clock", "Clock")
    part(".graphics", "Color", "Rectangle", "Line", "InstructionGroup")
    part(".graphics.texture", "Texture")
    part(".core.text.markup", "MarkupLabel")
    part(".uix.widget", "Widget")
    part(".uix.stencilview", "StencilView")
    part(".uix.boxlayout", "BoxLayout")
    part(".uix.gridlayout", "GridLayout")
    part(".uix.label", "Label")
    part(".uix.button", "Button")
    part(".uix.togglebutton", "ToggleButton")
    part(".uix.textinput", "TextInput")
    part(".uix.scrollview", "ScrollView")
    part(".uix.modalview", "ModalView")
    part(".uix.spinner", "Spinner")
    return KV


def kivy_rgba(colour, alpha=1.0):
    """A Tk colour ("#rrggbb", "black" or "white") as Kivy's (r, g, b, a)."""
    colour = {"black": "#000000", "white": "#ffffff"}.get(colour, colour)
    return (int(colour[1:3], 16) / 255, int(colour[3:5], 16) / 255,
            int(colour[5:7], 16) / 255, alpha)


def kivy_markup(text, mono_px=None):
    """Print for a Kivy label that reads markup: [, ] and & kept as they
    are, and the symbols Kivy's Roboto fonts lack (the menus' arrows) set
    in DejaVu Sans, which Kivy also brings, smaller in monospaced print of
    mono_px pixels so that the columns still line up."""
    if mono_px:
        start = "[font=DejaVuSans][size=%d]" % max(6, round(mono_px * 0.72))
        end = "[/size][/font]"
    else:
        start, end = "[font=DejaVuSans]", "[/font]"
    out, run = [], []
    for ch in text:
        if ord(ch) > 0xff and not 0x2010 <= ord(ch) <= 0x2027:
            run.append(ch)
            continue
        if run:
            out.append(start + "".join(run) + end)
            run = []
        out.append({"&": "&amp;", "[": "&bl;", "]": "&br;"}.get(ch, ch))
    if run:
        out.append(start + "".join(run) + end)
    return "".join(out)


class KivyFonts:
    """F()'s fonts in Kivy's terms: Roboto for print, Roboto Mono where the
    columns must line up, at a size in real pixels."""
    pt = 4 / 3          # as Tk counts pixels to a point on a desktop: on
                        # a phone too, so print keeps to the layout's size

    @classmethod
    def px(cls, size):
        return max(6, round(size * UI[0] * cls.pt))

    @staticmethod
    def mono(font):
        return font[0] in ("Menlo", "Courier")

    @classmethod
    def markup(cls, text, font):
        return kivy_markup(text, cls.px(font[1]) if cls.mono(font) else None)

    @classmethod
    def options(cls, font):
        family, size, style = font
        return {"font_name": "RobotoMono-Regular" if cls.mono(font)
                else "Roboto", "font_size": cls.px(size),
                "bold": "bold" in style, "italic": "italic" in style}


class KivyScreen:
    """The map in Kivy: a widget whose canvas holds, from the bottom, the
    tiles, the overlay and the two sprites."""

    ANCHOR_X = {"w": 0, "e": 1}

    ANCHOR_Y = {"n": 0, "s": 1}

    def __init__(self):
        kv = load_kivy()
        self.kv = kv
        screen = self
        self.game = None

        class MapArea(kv["StencilView"]):     # (drawing kept inside it)
            def on_touch_down(self, touch):
                if getattr(touch, "is_mouse_scrolling", False) or \
                        not self.collide_point(*touch.pos) or \
                        screen.game is None:
                    return super().on_touch_down(touch)
                x, y = int(touch.x - self.x), int(self.top - touch.y)
                if not screen.echo(x, y):
                    screen.game.tapped(Tap(x, y))
                return True
        self.widget = MapArea()
        with self.widget.canvas.before:
            kv["Color"](0, 0, 0, 1)
            bg = kv["Rectangle"]()
        self.widget.bind(pos=lambda w, v: setattr(bg, "pos", v),
                         size=lambda w, v: setattr(bg, "size", v))
        self.groups = {}
        for layer in ("grid", "overlay", "sprites"):
            g = self.groups[layer] = kv["InstructionGroup"]()
            self.widget.canvas.add(g)
        self.cells = []
        self.sprites = {}
        self.ts = 16
        self.last_tap = (0, -999, -999)
        self.labels = {}            # (text, font, ...) -> texture

    def echo(self, x, y):
        """Whether a tap at x, y is the last one over again: the same
        place within a third of a second, as when one touch reaches Kivy
        twice.  Answered for real, it could undo the first (opening a menu,
        then closing it)."""
        t, lx, ly = self.last_tap
        now = time.time()
        self.last_tap = (now, x, y)
        half = max(8, self.ts // 2)
        return now - t < 0.3 and abs(x - lx) < half and abs(y - ly) < half

    def kx(self, x):
        return self.widget.x + x

    def ky(self, y, h=0):
        """Kivy's y for the bottom of something h high whose top is at y."""
        return self.widget.y + self.widget.height - y - h

    def size(self):
        return int(self.widget.width), int(self.widget.height)

    def listen(self, game):
        """The map resized or moved: lay the tiles out afresh."""
        self.game = game
        trigger = self.kv["Clock"].create_trigger(lambda dt: game.layout())
        self.widget.bind(size=lambda *a: trigger(), pos=lambda *a: trigger())

    def texture(self, w, h, pixels):
        """A texture of RGBA pixels, top row first, drawn sharp."""
        tex = self.kv["Texture"].create(size=(w, h), colorfmt="rgba")
        tex.mag_filter = tex.min_filter = "nearest"
        stride = w * 4
        flipped = b"".join(pixels[i:i + stride]
                           for i in range((h - 1) * stride, -1, -stride))
        tex.blit_buffer(flipped, colorfmt="rgba", bufferfmt="ubyte")
        return tex

    def load_tiles(self, tiles):
        """Textures of all_tiles()'s pixel rows, and darkened copies of the
        terrain."""
        self.img, self.dimg = {}, {}
        self.add_tiles(tiles)

    def add_tiles(self, tiles):
        """More tiles, or new looks for old ones, once the game's begun."""
        self.add_rgba(make_tile_rgba(tiles)[0])

    def load_rgba(self, rgba):
        """Textures of tile_rgba()'s tiles, and of the darkened terrain."""
        self.img, self.dimg = {}, {}
        self.add_rgba(rgba)

    def add_rgba(self, rgba):
        for name, (flat, dark) in rgba.items():
            self.img[name] = self.texture(16, 16, flat)
            if dark is not None:
                self.dimg[name] = self.texture(16, 16, dark)

    def set_scale(self, s):
        """(The textures are drawn at whatever size the squares are.)"""

    def grid(self, cols, rows, ox, oy, ts):
        kv = self.kv
        for g in self.groups.values():
            g.clear()
        self.ts = ts
        grid = self.groups["grid"]
        grid.add(kv["Color"](1, 1, 1, 1))
        self.cells = []
        for j in range(rows):
            for i in range(cols):
                pos = (self.kx(ox + i * ts), self.ky(oy + j * ts, ts))
                cell = (kv["Rectangle"](pos=pos, size=(0, 0)),
                        kv["Rectangle"](pos=pos, size=(0, 0)))
                grid.add(cell[0])
                grid.add(cell[1])
                self.cells.append(cell)
        sprites = self.groups["sprites"]
        sprites.add(kv["Color"](1, 1, 1, 1))
        for which in ("fx", "missile"):
            r = self.sprites[which] = kv["Rectangle"](size=(0, 0))
            sprites.add(r)

    def cell(self, idx, layer, name):
        r = self.cells[idx][layer]
        if name is None:
            r.size = (0, 0)
            return
        r.texture = (self.dimg[name[1:]] if name[0] == "~"
                     else self.img[name])
        r.size = (self.ts, self.ts)

    def sprite(self, which, x, y, name):
        r = self.sprites.get(which)
        if r is None:
            return
        if name is None:
            r.size = (0, 0)
            return
        r.texture = self.img[name]
        r.pos = (self.kx(x), self.ky(y, self.ts))
        r.size = (self.ts, self.ts)

    def label(self, text, font, fill=None, justify="left"):
        """A texture of print, kept for next time."""
        key = (text, font, fill, justify, UI[0])
        tex = self.labels.get(key)
        if tex is None:
            if len(self.labels) > 2000:
                self.labels.clear()
            lab = self.kv["MarkupLabel"](
                text=KivyFonts.markup(text, font),
                color=kivy_rgba(fill or G.INK), halign=justify,
                **KivyFonts.options(font))
            lab.refresh()
            tex = self.labels[key] = lab.texture
        return tex

    def measure(self, font, s):
        return self.label(s, font).width if s else 0

    def linespace(self, font):
        return self.label("Ag", font).height

    def text_size(self, text, font):
        tex = self.label(text, font)
        return tex.width, tex.height

    def clear_overlay(self):
        self.groups["overlay"].clear()

    def add(self, colour, shape):
        g = self.groups["overlay"]
        g.add(self.kv["Color"](*kivy_rgba(colour)))
        g.add(shape)

    def rect(self, x0, y0, x1, y1, fill="", outline="", width=1):
        kv = self.kv
        x0, x1 = min(x0, x1), max(x0, x1)
        y0, y1 = min(y0, y1), max(y0, y1)
        pos, size = (self.kx(x0), self.ky(y1)), (x1 - x0, y1 - y0)
        if fill:
            self.add(fill, kv["Rectangle"](pos=pos, size=size))
        if outline:
            self.add(outline, kv["Line"](rectangle=pos + size,
                                         width=max(1, width * 0.75)))

    def text(self, x, y, text, font, fill, anchor="center", justify="left"):
        if not text:
            return
        tex = self.label(text, font, fill, justify)
        ax = 0.5 if anchor in ("center", "n", "s") else \
            self.ANCHOR_X[anchor[-1]]
        ay = 0.5 if anchor in ("center", "w", "e") else \
            self.ANCHOR_Y[anchor[0]]
        left, top = x - tex.width * ax, y - tex.height * ay
        g = self.groups["overlay"]
        g.add(self.kv["Color"](1, 1, 1, 1))
        g.add(self.kv["Rectangle"](texture=tex, size=tex.size,
                                   pos=(self.kx(left),
                                        self.ky(top, tex.height))))

    def map_image(self, rows, z, x, y):
        w, h = len(rows[0]), len(rows)
        px = bytearray()
        for row in rows:
            for c in row:
                px += bytes((int(c[1:3], 16), int(c[3:5], 16),
                             int(c[5:7], 16), 255))
        tex = self.texture(w, h, bytes(px))
        g = self.groups["overlay"]
        g.add(self.kv["Color"](1, 1, 1, 1))
        g.add(self.kv["Rectangle"](texture=tex, size=(w * z, h * z),
                                   pos=(self.kx(x), self.ky(y, h * z))))


class KivyShell:
    """The window round the map, in Kivy: the same bars, panel, log, entry
    and buttons as the Tk one, and Kivy's clock and keys."""

    def __init__(self):
        self.kv = load_kivy()
        self.fonts = []             # (widget, font): resized together
        self.raw = {}               # label -> its text, before markup
        self.log_lines = []
        self.entry_shown = False
        self.dialog = None
        self.tap_guard = 0
        self.app = None

    def screen_height(self):
        return self.kv["Window"].height

    def window_size(self):
        return tuple(int(v) for v in self.kv["Window"].size)

    def set_ui_scale(self, u):
        UI[0] = u
        for w, font in self.fonts:
            w.font_size = KivyFonts.px(font[1])
            if w in self.raw:
                w.text = KivyFonts.markup(self.raw[w], font)
        self.screen.labels.clear()
        self.show_log()

    def painted(self, widget, colour):
        """A widget with a background."""
        kv = self.kv
        with widget.canvas.before:
            kv["Color"](*kivy_rgba(colour))
            r = kv["Rectangle"](pos=widget.pos, size=widget.size)
        widget.bind(pos=lambda w, v: setattr(r, "pos", v),
                    size=lambda w, v: setattr(r, "size", v))
        return widget

    def label(self, font, colour, wrap=False, **kw):
        lab = self.kv["Label"](markup=True, color=kivy_rgba(colour),
                               halign="left", valign="top",
                               **dict(KivyFonts.options(font), **kw))
        self.fonts.append((lab, font))
        if wrap:
            lab.size_hint_y = None
            lab.height = 0
            lab.bind(texture_size=lambda w, v: setattr(w, "height", v[1]))
        else:
            lab.size_hint = (None, None)
            lab.bind(texture_size=lambda w, v: setattr(w, "size", v))
        return lab

    def button(self, text, command, font=None, cls="Button", **kw):
        font = font or F("Helvetica", 13)
        b = self.kv[cls](text=text, font_size=KivyFonts.px(font[1]),
                         bold="bold" in font[2], **kw)
        self.fonts.append((b, font))
        if command:
            b.bind(on_release=lambda w: command())
        return b

    def build(self, game, buttons, big):
        kv = self.kv
        self.game = game
        if not ANDROID:
            kv["Window"].system_size = (1180, 860) if big else (980, 720)
        kv["Window"].clearcolor = kivy_rgba(G.PANEL)
        self.root = self.painted(kv["BoxLayout"](orientation="vertical"),
                                 G.PANEL)
        top = self.top = kv["BoxLayout"](size_hint_y=None, height=S(30),
                                         padding=(S(10), S(6)),
                                         spacing=S(20))
        top.add_widget(self.label(F(*G.BANNER_FONT), G.ACCENT,
                                  text=G.BANNER))
        self.status = self.label(F("Helvetica", 12), G.INK_DIM)
        top.add_widget(self.status)
        top.add_widget(kv["Widget"]())
        self.turns = self.label(F("Helvetica", 12), G.INK_DIM)
        top.add_widget(self.turns)
        self.root.add_widget(top)

        self.body = kv["BoxLayout"]()
        self.left = kv["BoxLayout"](orientation="vertical")
        self.screen = KivyScreen()
        self.left.add_widget(self.screen.widget)
        self.log_view = self.painted(kv["ScrollView"](
            size_hint_y=None, height=S(100), do_scroll_x=False,
            bar_width=S(4)), G.LOG_BG)
        self.log = self.label(F(*MONO), G.INK, wrap=True,
                              padding=(S(8), S(4)))
        self.log.bind(width=lambda w, v: setattr(w, "text_size", (v, None)))
        self.log_view.add_widget(self.log)
        self.left.add_widget(self.log_view)
        self.talkbar = self.painted(kv["BoxLayout"](
            size_hint_y=None, height=S(34), padding=(S(8), S(4)),
            spacing=S(6)), G.PANEL)
        self.prompt = self.label(F(*MONO), G.ACCENT, text="Ask about:")
        self.talkbar.add_widget(self.prompt)
        self.entry = kv["TextInput"](
            multiline=False, write_tab=False, text_validate_unfocus=False,
            background_color=kivy_rgba(G.LOG_BG),
            foreground_color=kivy_rgba(G.INK), cursor_color=kivy_rgba(G.INK),
            **{k: v for k, v in KivyFonts.options(F(*MONO)).items()
               if k in ("font_name", "font_size")})
        self.fonts.append((self.entry, F(*MONO)))
        self.entry.bind(on_text_validate=lambda *a: game.on_entry())
        self.talkbar.add_widget(self.entry)
        if ANDROID:                 # the keyboard mustn't hide what's typed
            kv["Window"].softinput_mode = "below_target"
        self.body.add_widget(self.left)

        self.side = kv["BoxLayout"](orientation="vertical",
                                    size_hint_x=None, width=S(250),
                                    padding=(S(10), S(8)), spacing=S(4))
        self.panelrow = kv["BoxLayout"](size_hint_y=None, height=0,
                                        spacing=S(10))
        self.panel = self.label(F(*MONO), G.INK, wrap=True)
        self.panel2 = self.label(F(*MONO), G.INK, wrap=True)
        for p in (self.panel, self.panel2):
            p.bind(texture_size=lambda w, v: self.fit_panel())
        self.panelrow.add_widget(self.panel)
        self.condition = self.label(F("Menlo", 12, "bold"), G.BAD, wrap=True)
        self.side.add_widget(self.panelrow)
        self.side.add_widget(self.condition)
        self.spacer = kv["Widget"]()        # (wide: the rest of the height)
        self.side.add_widget(self.spacer)
        self.body.add_widget(self.side)
        self.root.add_widget(self.body)

        self.bar = kv["GridLayout"](size_hint_y=None, height=S(40),
                                    padding=S(2), spacing=S(4))
        self.btn = {}
        for key, label, cmd in buttons:
            self.btn[key] = b = self.button(label, cmd)
            self.bar.add_widget(b)
        self.root.add_widget(self.bar)
        self.listen(game)
        self.screen.listen(game)
        return self.screen

    def fit_panel(self):
        self.panelrow.height = max(self.panel.height, self.panel2.height
                                   if self.panel2.parent else 0)

    def arrange(self, tall, W):
        """Wide: the panel at the side, the buttons in a row; tall (a phone
        held upright): the panel underneath, the buttons in rows."""
        lh = self.screen.linespace(F(*MONO))
        self.top.height = self.screen.linespace(
            F(*G.BANNER_FONT)) + S(12)
        self.talkbar.height = lh + S(14)
        self.log_view.height = lh * (5 if tall else 7) + S(8)
        each = max(self.screen.measure(F("Helvetica", 13), b.text)
                   for b in self.btn.values()) + S(28)
        n = len(self.btn)
        rows = 2 if tall else 1
        while rows < n and -(-n // rows) * each > W:
            rows += 1
        self.bar.cols = -(-n // rows)
        self.bar.height = rows * (lh + S(22)) + S(4)
        self.body.remove_widget(self.side)
        if tall:
            self.body.orientation = "vertical"
            self.side.size_hint = (1, None)
            self.spacer.size_hint_y = None
            self.spacer.height = 0
            self.side.bind(minimum_height=self.side.setter("height"))
            self.side.height = self.side.minimum_height
            wrap_ = (W - S(50)) // 2
        else:
            self.body.orientation = "horizontal"
            self.side.unbind(minimum_height=self.side.setter("height"))
            self.side.size_hint = (None, 1)
            self.side.width = S(250)
            self.spacer.size_hint_y = 1
            wrap_ = S(230)
        self.body.add_widget(self.side)
        for p in (self.panel, self.panel2):
            p.text_size = (wrap_, None)
        self.condition.text_size = (W - S(24) if tall else S(230), None)

    def set_label(self, label, text):
        if self.raw.get(label) != text:
            self.raw[label] = text
            label.text = KivyFonts.markup(text, dict(self.fonts)[label])

    def set_status(self, text):
        self.set_label(self.status, text)

    def set_clock(self, text):
        self.set_label(self.turns, text)

    def set_condition(self, text):
        self.set_label(self.condition, text)

    def set_panel(self, first, second=None):
        self.set_label(self.panel, "\n".join(first))
        if second is None:
            if self.panel2.parent:
                self.panelrow.remove_widget(self.panel2)
        else:
            self.set_label(self.panel2, "\n".join(second))
            if not self.panel2.parent:
                self.panelrow.add_widget(self.panel2)
        self.fit_panel()

    def log_add(self, text, tag=None):
        self.log_lines = self.log_lines[-150:] + [(text, tag)]
        self.show_log()

    def show_log(self):
        px = KivyFonts.px(MONO[1])
        lines = []
        for text, tag in self.log_lines:
            line = "[color=%s]%s[/color]" % (G.LOG_TAGS.get(tag, G.INK),
                                              kivy_markup(text, px))
            lines.append("[b]%s[/b]" % line if tag == "quest" else line)
        self.log.text = "\n".join(lines)
        self.kv["Clock"].schedule_once(
            lambda dt: setattr(self.log_view, "scroll_y", 0), 0)

    def log_clear(self):
        self.log_lines = []
        self.log.text = ""

    def show_entry(self, focus):
        self.prompt.text = "Ask about:"
        self.entry.text = ""
        if not self.entry_shown:
            self.left.add_widget(self.talkbar)      # under the log
            self.entry_shown = True
        if focus:
            self.entry.focus = True

    def set_prompt(self, text):
        self.prompt.text = text

    def hide_entry(self):
        if self.entry_shown:
            self.entry.focus = False
            self.left.remove_widget(self.talkbar)
            self.entry_shown = False

    def take_entry(self):
        text, self.entry.text = self.entry.text, ""
        return text

    def after(self, ms, fn, *args):
        return self.kv["Clock"].schedule_once(lambda dt: fn(*args),
                                              ms / 1000)

    def after_idle(self, fn, *args):
        return self.kv["Clock"].schedule_once(lambda dt: fn(*args), 0)

    def cancel(self, job):
        job.cancel()

    def ask_form(self, title, form, done):
        """The Tk dialog's form (see The form, above) in one scrolling column:
        done(who), or done(None) if cancelled."""
        if self.dialog is not None:
            return
        self.game.fit()             # (it may open before the first fit)
        kv = self.kv
        W, H = self.window_size()
        width = min(W - S(16), S(form.get("kivy_width", 640)))
        view = kv["ModalView"](size_hint=(None, None), auto_dismiss=False,
                               width=width, background_color=(0, 0, 0, .6))
        scroll = self.painted(kv["ScrollView"](do_scroll_x=False), G.PANEL)
        box = kv["BoxLayout"](orientation="vertical", size_hint_y=None,
                              padding=(S(18), S(14)), spacing=S(6))
        box.bind(minimum_height=box.setter("height"))
        inner = width - 2 * S(18)
        small = F("Helvetica", form.get("size", 12))
        head = F("Helvetica", form.get("size", 12), "bold")
        group_id = "%s-%d" % (title, id(view))

        def wrapped(text, font, colour):
            lab = self.label(font, colour, wrap=True,
                             text=KivyFonts.markup(text, font))
            lab.text_size = (inner, None)
            return lab

        def put(lab, text, colour=None):
            lab.text = KivyFonts.markup(text, dict(self.fonts)[lab])
            if colour:
                lab.color = kivy_rgba(colour)
        text, font = form["heading"]
        box.add_widget(wrapped(text, font, G.ACCENT))
        if form.get("subheading"):
            box.add_widget(wrapped(form["subheading"],
                                   F("Helvetica", 11, "italic"), G.INK_DIM))
        bh = self.screen.linespace(F("Helvetica", 13, "bold")) + S(14)
        name = None
        if form.get("name") is not None:
            row = kv["BoxLayout"](size_hint_y=None, spacing=S(8),
                                  height=self.screen.linespace(F(*MONO)) +
                                  S(16))
            if form.get("name_label", "Name:"):
                row.add_widget(self.label(F("Helvetica", 13), G.INK,
                                          text=form.get("name_label",
                                                        "Name:")))
            name = kv["TextInput"](
                text=form["name"], multiline=False, write_tab=False,
                background_color=kivy_rgba(G.LOG_BG),
                foreground_color=kivy_rgba(G.INK),
                cursor_color=kivy_rgba(G.INK),
                **{k: v for k, v in KivyFonts.options(F(*MONO)).items()
                   if k in ("font_name", "font_size")})
            row.add_widget(name)
            box.add_widget(row)
        getters = {}            # choice key -> () -> value
        setters = {}            # choice key -> (value) -> None
        lines = []              # (label, fn(who))
        refresh = []

        def toggles(key, options, chosen, font, cols):
            """A grid of buttons, one of them down; returns the grid and a
            getter."""
            grid = kv["GridLayout"](cols=cols, size_hint_y=None,
                                    spacing=S(4))
            grid.bind(minimum_height=grid.setter("height"))
            picks = {}
            for label, v in options:
                b = picks[v] = self.button(
                    label, None, font, "ToggleButton",
                    group="%s-%s" % (group_id, key),
                    allow_no_selection=False,
                    state="down" if v == chosen else "normal",
                    size_hint_y=None, height=bh)
                b.value = v
                b.bind(state=lambda w, s: s == "down" and show())
                grid.add_widget(b)
            return grid, lambda: next((v for v, b in picks.items()
                                       if b.state == "down"), chosen)
        many = 2 if inner < S(520) else 3
        if form.get("sexes"):
            grid, getters["sex"] = toggles("sex", [
                (label, s) for s, label in form["sexes"]], form["sex"],
                small, len(form["sexes"]))
            box.add_widget(grid)
        fields = sorted(form["fields"], key=lambda f: f.get("column", 0))
        preview = None
        pcol = form.get("preview_column", 0)

        def add_preview():
            nonlocal preview
            preview = kv["Widget"](size_hint=(None, None),
                                   size=(S(128), S(128)))
            holder = kv["BoxLayout"](size_hint_y=None, height=S(128))
            holder.add_widget(preview)
            box.add_widget(holder)
        for f in fields:
            if form.get("preview") and preview is None and \
                    f.get("column", 0) >= pcol:
                add_preview()       # at the top of its column
            kind = f["kind"]
            if kind in ("choice", "radios"):
                if f.get("label"):
                    box.add_widget(wrapped(f["label"], head, G.ACCENT))
                holder = kv["BoxLayout"](size_hint_y=None, height=0)
                box.add_widget(holder)
                state = {"values": None, "get": lambda f=f: f["default"],
                         "set": lambda v: None}

                def fill(who, f=f, holder=holder, state=state):
                    if f["kind"] == "radios":
                        values = [v for v, _ in f["values"]]
                        options = [(label, v) for v, label in f["values"]]
                    else:
                        values = f["values"](who) if callable(f["values"]) \
                            else f["values"]
                        options = [(v, v) for v in values]
                    if values == state["values"]:
                        return
                    old = state["get"]()
                    chosen = old if old in values else values[0]
                    holder.clear_widgets()
                    if f.get("menu"):
                        sp = kv["Spinner"](
                            text=chosen, values=values, size_hint_y=None,
                            height=bh, font_size=KivyFonts.px(small[1]))
                        sp.bind(text=lambda w, v: show())
                        holder.add_widget(sp)
                        holder.height = bh
                        state["get"] = lambda sp=sp: sp.text
                        state["set"] = lambda v, sp=sp: setattr(sp, "text",
                                                                v)
                    else:
                        grid, get = toggles(
                            f.get("key", "r"), options, chosen,
                            head if f.get("bold") else small,
                            f.get("cols", many))
                        holder.add_widget(grid)
                        grid.bind(height=lambda w, v, h=holder:
                                  setattr(h, "height", v))
                        holder.height = grid.height
                        state["get"] = get

                        def put_(v, grid=grid):
                            for b in grid.children:
                                if getattr(b, "value", None) == v:
                                    b.state = "down"
                        state["set"] = put_
                    state["values"] = values
                getters[f["key"]] = lambda state=state: state["get"]()
                setters[f["key"]] = lambda v, state=state: state["set"](v)
                refresh.append(fill)
            elif kind == "points":
                box.add_widget(wrapped(f["label"], head, G.ACCENT))
                for k in f["keys"]:
                    r = kv["BoxLayout"](size_hint_y=None, height=bh,
                                        spacing=S(6))
                    lab = self.label(F(*MONO), G.INK,
                                     pos_hint={"center_y": .5})
                    lines.append((lab, lambda who, k=k, f=f: f["line"](k)))
                    r.add_widget(lab)
                    r.add_widget(kv["Widget"]())
                    for d, t in ((-1, "-"), (1, "+")):
                        r.add_widget(self.button(
                            t, lambda k=k, d=d, f=f: (f["bump"](k, d),
                                                      show()),
                            F("Helvetica", 14, "bold"), size_hint_x=None,
                            width=bh * 1.4))
                    box.add_widget(r)
            elif kind == "checks":
                box.add_widget(wrapped(f["label"], head, G.ACCENT))
                grid = kv["GridLayout"](cols=f.get("cols", 2),
                                        size_hint_y=None, spacing=S(4))
                grid.bind(minimum_height=grid.setter("height"))
                buttons = {}
                for item, label, enabled in f["items"]:
                    b = buttons[item] = self.button(
                        label, None, small, "ToggleButton",
                        state="down" if f["on"](item) else "normal",
                        disabled=not enabled, size_hint_y=None, height=bh)
                    b.bind(on_release=lambda w, item=item, f=f: (
                        f["toggle"](item), show()))
                    grid.add_widget(b)
                box.add_widget(grid)

                def sync(who, f=f, buttons=buttons):
                    for item, _, _ in f["items"]:
                        buttons[item].state = "down" if f["on"](item) \
                            else "normal"
                refresh.append(sync)
            elif kind == "text":
                lab = wrapped("", f.get("font", F(*MONO)),
                              f.get("colour", G.INK))
                box.add_widget(lab)
                lines.append((lab, f["fn"]))
        if form.get("preview") and preview is None:
            add_preview()
        sheet_box = kv["BoxLayout"](orientation="vertical", size_hint_y=None,
                                    spacing=S(8))
        sheet_box.bind(minimum_height=sheet_box.setter("height"))
        box.add_widget(sheet_box)
        sheet_labels = []
        error = wrapped("", small, G.BAD)
        box.add_widget(error)

        def current():
            who = {key: get() for key, get in getters.items()}
            who["name"] = name.text if name is not None else ""
            who.setdefault("sex", form.get("sex", ""))
            return who

        closed = []

        def show():
            if closed:              # (a last layout as it goes)
                return
            who = current()
            new = form.get("renamed", lambda w: None)(who)
            if new is not None and name is not None:
                name.text = new
            for fn in refresh:
                fn(who)
            who = current()
            for lab, fn in lines:
                put(lab, fn(who))
            if preview is not None:
                rows = form["preview"](who)
                px = bytearray()
                for row in rows:
                    for c in row:
                        c = c or G.LOG_BG
                        px += bytes((int(c[1:3], 16), int(c[3:5], 16),
                                     int(c[5:7], 16), 255))
                tex = self.screen.texture(16, 16, bytes(px))
                preview.canvas.clear()
                with preview.canvas:
                    kv["Color"](1, 1, 1, 1)
                    kv["Rectangle"](texture=tex, pos=preview.pos,
                                    size=preview.size)
            parts = form["sheet"](who)
            while len(sheet_labels) < len(parts):
                lab = wrapped("", F(*MONO), G.INK)
                sheet_box.add_widget(lab)
                sheet_labels.append(lab)
            for lab, (text, colour, font) in zip(sheet_labels, parts):
                lab.font_size = KivyFonts.px(font[1])
                lab.font_name = KivyFonts.options(font)["font_name"]
                lab.bold = "bold" in font[2]
                lab.italic = "italic" in font[2]
                self.fonts = [(w, fo) if w is not lab else (w, font)
                              for w, fo in self.fonts]
                put(lab, text, colour)
            for lab in sheet_labels[len(parts):]:
                put(lab, "")
            put(error, "")

        def act(fn):
            new = fn(current())
            if isinstance(new, str) and name is not None:
                name.text = new
            elif isinstance(new, dict):
                for key, value in new.items():
                    setters[key](value)
            show()

        def close():
            closed.append(True)
            widgets = set()
            todo = [view]
            while todo:
                w = todo.pop()
                widgets.add(w)
                todo += w.children
            self.fonts = [(w, f) for w, f in self.fonts
                          if w not in widgets]
            self.dialog = None
            view.dismiss()
            self.tap_guard = time.time() + 0.6

        def begin(*_):
            if self.dialog is None:
                return
            who = current()
            problem = form.get("check", lambda w: None)(who)
            if problem:
                put(error, problem)
                return
            close()
            done(who)

        def cancel(*_):
            if self.dialog is None or not form.get("cancel", True):
                return
            close()
            done(None)
        bar = kv["GridLayout"](cols=2, size_hint_y=None, spacing=S(8))
        bar.bind(minimum_height=bar.setter("height"))
        for label, fn in form.get("actions", ()):
            bar.add_widget(self.button(label, lambda fn=fn: act(fn),
                                       size_hint_y=None, height=bh))
        if form.get("cancel", True):
            bar.add_widget(self.button("Cancel", cancel, size_hint_y=None,
                                       height=bh))
        bar.add_widget(self.button(form.get("begin", "Begin"), begin,
                                   size_hint_y=None, height=bh))
        box.add_widget(kv["Widget"](size_hint_y=None, height=S(6)))
        box.add_widget(bar)
        show()
        if name is not None:
            name.bind(on_text_validate=begin)
        scroll.add_widget(box)
        view.add_widget(scroll)
        box.bind(height=lambda w, v: setattr(view, "height",
                                             min(v, H - S(16))))
        if preview is not None:
            preview.bind(pos=lambda *a: show())
        self.dialog = {"begin": begin, "cancel": cancel, "name": name}
        view.open()
        if not ANDROID and name is not None:
            def focus(dt):              # (no on-screen keyboard on a phone)
                name.focus = True
                name.select_all()
            self.kv["Clock"].schedule_once(focus, 0.1)

    def dialog_shrunk(self):
        return False

    def listen(self, game):
        win = self.kv["Window"]

        def key_down(window, key, scancode, codepoint, modifiers):
            ctrl = "ctrl" in modifiers or "meta" in modifiers
            if key == ord("q") and ctrl:
                game.quit()
                return True
            d = self.dialog
            if d is not None:
                if key == 27:
                    d["cancel"]()
                elif key in (13, 271) and not getattr(d["name"], "focus", False):
                    d["begin"]()
                return key == 27
            if self.entry.focus:
                if key == 27:
                    game.end_talk()
                    return True
                if key in (273, 274) and game.talk:
                    game.on_key(Key(KIVY_KEYS[key], 0))     # choosing
                    return True
                return False            # typing a word to say
            name = KIVY_KEYS.get(key)
            if name is None and codepoint:
                name = KIVY_CHARS.get(codepoint, codepoint)
                if "shift" in modifiers and codepoint.isalpha():
                    name = codepoint.upper()
            if name is None:
                return False
            if name == "Escape" and game.talk:
                game.end_talk()         # (the Back button, on a phone)
                return True
            game.on_key(Key(name, (0x04 if ctrl else 0) |
                            (0x08 if "alt" in modifiers else 0)))
            return True
        win.bind(on_key_down=key_down)
        win.bind(on_resize=lambda *a: game.on_resize())
        win.bind(on_request_close=lambda *a, **k: game.quit() or True)

    def set_icon(self):
        path = os.path.join(tempfile.gettempdir(), G.ICON_NAME + "-icon.png")
        try:
            with open(path, "wb") as f:
                f.write(base64.b64decode(G.ICON_PNG))
            self.kv["Window"].set_icon(path)
        except OSError:
            pass

    def run(self, make_game):
        """Open the window saying the game is on its way, and only then
        make it (make_game(): the slow part, with every tile to draw and
        every tune to write), and put it in the window in place of that.
        A phone takes a while over it, and a blank window looks stuck."""
        kv, shell = self.kv, self
        Clock, Window = kv["Clock"], kv["Window"]
        Window.clearcolor = kivy_rgba(G.PANEL)
        loading = kv["BoxLayout"](orientation="vertical")
        size = min(Window.width, Window.height)
        loading.add_widget(kv["Widget"]())
        loading.add_widget(kv["Label"](
            text=G.TITLE, bold=True, color=kivy_rgba(G.ACCENT),
            font_size=max(18, size // 11), size_hint_y=None,
            height=max(30, size // 7)))
        loading.add_widget(kv["Label"](
            text="Loading...", color=kivy_rgba(G.INK_DIM),
            font_size=max(12, size // 22), size_hint_y=None,
            height=max(20, size // 10)))
        loading.add_widget(kv["Widget"]())

        class App(kv["App"]):
            title = G.TITLE
            game = None

            def build(app):
                return loading

            def on_start(app):
                """The game, once "Loading..." has been drawn (twice, as
                the first frame on a phone can come before the window's
                shown)."""
                Window.bind(on_flip=app.drawn)

            def drawn(app, *args):
                app.flips = getattr(app, "flips", 0) + 1
                if app.flips == 2:
                    Window.unbind(on_flip=app.drawn)
                    Clock.schedule_once(app.begin, 0)

            def begin(app, dt):
                game = make_game()
                Window.remove_widget(loading)
                Window.add_widget(shell.root)
                app.root = shell.root
                app.game = game
                # Fit the window now it's up: a phone's comes up at its
                # size without ever being resized.
                Clock.schedule_once(lambda dt: game.fit(True), 0)

            def on_pause(app):
                """Switched away from: Android may close the app without
                another word, so the game is saved now."""
                if app.game:
                    app.game.save()
                    app.game.sound.stop_music()
                return True

            def on_resume(app):
                if app.game:
                    app.game.sound.tick()
        # Kivy names the app after its class
        App.__name__ = App.__qualname__ = "".join(G.TITLE.split())
        self.app = App()
        self.app.run()

    def close(self):
        if self.app is not None:
            self.app.stop()
        else:
            self.kv["Window"].close()
