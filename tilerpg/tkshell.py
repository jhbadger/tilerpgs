"""The display layer in Tk: the screen (the map) and the shell (the window
round it)."""

import time

from . import G
from .core import ANDROID, tk
from .art import shade
from .ui import F, init_fonts, MONO, S, set_fonts, tkf, UI
from .build import set_window_icon


# ── The display layer ───────────────────────────────────────────────────────
# The game draws through two objects: a shell (the window round the map: the
# bars, the side panel, the log, the "Ask about:" entry, the buttons, the new
# character dialog, the clock and the keys) and a screen (the map: a grid of
# tiles, two sprites, and an overlay of menus, the map and pages of text).
# Here they are in Tk; kivyshell.py has them in Kivy. Screens count pixels
# from the top left of the map.


class TkScreen:
    """The map in Tk: a canvas of tile images, two to a square (the ground
    and what stands on it), a flash and a missile over them, and over all
    of those the overlay."""

    def __init__(self, canvas):
        self.c = canvas
        self.cells = []
        self.fx = self.missile = None
        self.map_imgs = []          # pictures on the overlay

    def size(self):
        return self.c.winfo_width(), self.c.winfo_height()

    def load_tiles(self, tiles):
        """16px images of all_tiles()'s pixel rows ("#rrggbb", or None for
        nothing in a sprite), and darkened copies of the terrain for
        squares remembered but not seen."""
        self.base, self.dark = {}, {}
        self.add_tiles(tiles)

    def add_tiles(self, tiles):
        """More tiles, or new looks for old ones, once the game's begun."""
        for name, px in tiles.items():
            img = tk.PhotoImage(width=16, height=16)
            if name.split("@")[0] in G.SPRITES:
                for y, row in enumerate(px):
                    x = 0
                    while x < 16:
                        c = row[x]
                        x1 = x
                        while x1 < 16 and row[x1] == c:
                            x1 += 1
                        if c:
                            img.put(c, to=(x, y, x1, y + 1))
                        x = x1
            else:
                img.put(" ".join("{" + " ".join(r) + "}" for r in px))
                dark = tk.PhotoImage(width=16, height=16)
                dark.put(" ".join("{" + " ".join(shade(c, 0.36) for c in r)
                                  + "}" for r in px))
                self.dark[name] = dark
            self.base[name] = img
        if hasattr(self, "s"):
            self.set_scale()

    def set_scale(self, s=None):
        self.s = s = s or getattr(self, "s", 1)
        self.img = {n: i.zoom(s) for n, i in self.base.items()}
        self.dimg = {n: i.zoom(s) for n, i in self.dark.items()}

    def grid(self, cols, rows, ox, oy, ts):
        """Clear everything, and lay out cols x rows empty squares of ts
        pixels from ox, oy."""
        c = self.c
        c.delete("all")
        self.cells = []
        for j in range(rows):
            for i in range(cols):
                x, y = ox + i * ts, oy + j * ts
                self.cells.append((
                    c.create_image(x, y, anchor="nw", state="hidden"),
                    c.create_image(x, y, anchor="nw", state="hidden")))
        self.fx = c.create_image(0, 0, anchor="nw", state="hidden")
        self.missile = c.create_image(0, 0, anchor="nw", state="hidden")

    def cell(self, idx, layer, name):
        """Show a tile in a square (layer 0 the ground, 1 what's on it):
        None for nothing, "~name" for the darkened, remembered one."""
        item = self.cells[idx][layer]
        if name is None:
            self.c.itemconfig(item, state="hidden")
        elif name[0] == "~":
            self.c.itemconfig(item, image=self.dimg[name[1:]],
                              state="normal")
        else:
            self.c.itemconfig(item, image=self.img[name], state="normal")

    def sprite(self, which, x, y, name):
        """Show the "fx" or "missile" sprite at x, y (None hides it)."""
        item = self.fx if which == "fx" else self.missile
        if name is None:
            self.c.itemconfig(item, state="hidden")
            return
        self.c.coords(item, x, y)
        self.c.itemconfig(item, image=self.img[name], state="normal")
        self.c.tag_raise(item)

    def clear_overlay(self):
        self.c.delete("overlay")
        self.map_imgs = []

    def rect(self, x0, y0, x1, y1, fill="", outline="", width=1):
        self.c.create_rectangle(x0, y0, x1, y1, fill=fill, outline=outline,
                                width=width, tags="overlay")

    def text(self, x, y, text, font, fill, anchor="center", justify="left"):
        self.c.create_text(x, y, text=text, fill=fill, font=tkf(font),
                           anchor=anchor, justify=justify, tags="overlay")

    def measure(self, font, s):
        return tkf(font).measure(s)

    def linespace(self, font):
        return tkf(font).metrics("linespace")

    def text_size(self, text, font):
        lines = text.split("\n")
        return (max(self.measure(font, s) for s in lines),
                len(lines) * self.linespace(font))

    def map_image(self, rows, z, x, y):
        """A picture of rows of "#rrggbb" colours, each pixel z square."""
        img = tk.PhotoImage(width=len(rows[0]), height=len(rows))
        img.put(" ".join("{" + " ".join(r) + "}" for r in rows))
        img = img.zoom(z)
        self.map_imgs.append(img)       # Tk doesn't keep them itself
        self.c.create_image(x, y, image=img, anchor="nw", tags="overlay")


# The form for ask_form, the dialogs that make a character (and the like):
# a dict of
#   heading      (text, font); subheading: a line under it, optional
#   name         the name to start with (None: no name to type);
#                name_label: "Name:" or the like
#   sexes, sex   ((value, label), ...) beside the name, and which to start on
#   fields       a list of dicts, each with a kind, and a column (0, 1...;
#                the sheet comes after them all):
#                  choice: key, label, values (a list, or a function of
#                          who), default; bold, menu (a drop-down), cols
#                  radios: key, values ((value, label), ...), default: a row
#                  points: label, keys, line(key) -> its text, bump(key, d)
#                  checks: label, items ((item, label, enabled), ...),
#                          on(item) -> bool, toggle(item)
#                  text:   fn(who) -> text; colour, font
#   preview      fn(who) -> 16 rows of 16 "#rrggbb" (or None): a picture;
#                preview_column, preview_zoom
#   sheet        fn(who) -> [(text, colour, font), ...]: the right column
#   actions      ((label, fn(who)), ...): buttons on the left; a fn that
#                returns a str puts it in as the name, a dict {key: value}
#                sets those choices
#   renamed      fn(who) -> a new name, or None: asked at every change
#   begin        the label of the button that's done; check(who) -> what's
#                wrong, or None; cancel: False if it can't be cancelled
#   size         the print size (12); sheet_wrap, kivy_width
# who is {"name", "sex", and each choice's key: its value}.


class TkShell:
    """The window round the map, in Tk."""

    def __init__(self, root):
        self.root = root
        self.dialog = None
        self.small_dialog = None
        self.tap_guard = 0          # until when a tap on the map is ignored
        init_fonts(root)

    def screen_height(self):
        return self.root.winfo_screenheight()

    def window_size(self):
        return self.root.winfo_width(), self.root.winfo_height()

    def build(self, game, buttons, big):
        """The window's parts, with the buttons ((key, label, command), ...)
        and the game listening to them; returns the screen."""
        self.game = game
        root = self.root
        root.title(G.TITLE)
        root.configure(bg=G.PANEL)
        if not ANDROID:
            root.minsize(760, 580)
            root.geometry("1200x880" if big else "1000x740")

        top = tk.Frame(root, bg=G.PANEL)
        top.pack(fill="x")
        tk.Label(top, text=G.BANNER, bg=G.PANEL, fg=G.ACCENT,
                 font=tkf(F(*G.BANNER_FONT))).pack(
                     side="left", padx=10, pady=6)
        self.status = tk.Label(top, bg=G.PANEL, fg=G.INK_DIM,
                               font=tkf(F("Helvetica", 12)))
        self.status.pack(side="left", padx=10)
        self.turns = tk.Label(top, bg=G.PANEL, fg=G.INK_DIM,
                              font=tkf(F("Helvetica", 12)))
        self.turns.pack(side="right", padx=10)

        bar = self.bar = tk.Frame(root, bg=G.PANEL)
        bar.pack(side="bottom", fill="x")
        self.btn = {}
        for key, label, cmd in buttons:
            b = tk.Button(bar, text=label, command=cmd, width=G.BUTTON_WIDTH,
                          highlightbackground=G.PANEL, takefocus=0)
            self.btn[key] = b       # placed by arrange(), in one row or more

        body = tk.Frame(root, bg=G.PANEL)
        body.pack(fill="both", expand=True)
        side = self.sidebar = tk.Frame(body, bg=G.PANEL, width=250)
        side.pack(side="right", fill="y")
        side.pack_propagate(False)
        self.panelrow = tk.Frame(side, bg=G.PANEL)
        self.panelrow.pack(fill="x")
        mono = tkf(F(*MONO))
        wrap = S(G.PANEL_WRAP) if G.PANEL_WRAP else 0
        self.panel = tk.Label(self.panelrow, bg=G.PANEL, fg=G.INK, font=mono,
                              justify="left", anchor="nw", wraplength=wrap)
        self.panel.pack(side="left", fill="x", expand=True, anchor="n",
                        padx=10, pady=(8, 0))
        self.panel2 = tk.Label(self.panelrow, bg=G.PANEL, fg=G.INK, font=mono,
                               justify="left", anchor="nw", wraplength=wrap)
        self.condition = tk.Label(side, bg=G.PANEL, fg=G.BAD, justify="left",
                                  anchor="nw",
                                  font=tkf(F("Menlo", 12, "bold")),
                                  wraplength=wrap)
        self.condition.pack(fill="x", padx=10)

        left = self.leftside = tk.Frame(body, bg=G.PANEL)
        left.pack(side="left", fill="both", expand=True)
        self.log = tk.Text(left, height=8, bg=G.LOG_BG, fg=G.INK, font=mono,
                           wrap="word", bd=0, highlightthickness=0,
                           padx=8, pady=4, state="disabled", takefocus=0)
        self.log.pack(side="bottom", fill="x")
        for tag, color in G.LOG_TAGS.items():
            self.log.tag_configure(tag, foreground=color)
        self.log.tag_configure("quest", font=tkf(F("Menlo", 12, "bold")))
        self.talkbar = tk.Frame(left, bg=G.PANEL)
        self.prompt = tk.Label(self.talkbar, text="Ask about:", bg=G.PANEL,
                               fg=G.ACCENT, font=mono)
        self.prompt.pack(side="left", padx=(8, 4), pady=4)
        self.entry = tk.Entry(self.talkbar, bg=G.LOG_BG, fg=G.INK, font=mono,
                              insertbackground=G.INK, highlightthickness=0,
                              bd=1)
        self.entry.pack(side="left", fill="x", expand=True, padx=(0, 8),
                        pady=4)
        self.entry.bind("<Return>", lambda e: game.on_entry() or "break")
        self.entry.bind("<Escape>", lambda e: game.end_talk())
        self.canvas = tk.Canvas(left, bg="black", highlightthickness=0)
        self.canvas.pack(fill="both", expand=True)

        self.canvas.bind("<Configure>", lambda e: game.layout())
        root.bind("<Configure>", lambda e: e.widget is root and
                  game.on_resize(), add="+")
        self.canvas.bind("<ButtonPress-1>", game.tapped)
        root.bind("<KeyPress>", game.on_key)
        for k in ("Control-q", "Command-q"):
            root.bind("<%s>" % k, lambda e: game.quit())
        root.protocol("WM_DELETE_WINDOW", game.quit)
        return TkScreen(self.canvas)

    def set_ui_scale(self, u):
        set_fonts(u)

    def arrange(self, tall, W):
        """Wide: the panel at the side, the buttons in a row; tall (a phone
        held upright): the panel underneath, the buttons in rows."""
        n = len(self.btn)
        self.root.update_idletasks()
        each = max(b.winfo_reqwidth() for b in self.btn.values()) + S(4)
        rows = 2 if tall else 1
        while rows < n and -(-n // rows) * each > W:
            rows += 1
        per = -(-n // rows)
        for i, b in enumerate(self.btn.values()):
            b.grid(row=i // per, column=i % per, sticky="ew", padx=S(2),
                   pady=S(4))
        for col in range(n):
            self.bar.columnconfigure(col, weight=int(col < per),
                                     uniform="b" if col < per else "")
        sb = self.sidebar
        sb.pack_forget()
        if tall:
            sb.pack_propagate(True)
            sb.pack(side="bottom", fill="x", before=self.leftside)
            wrapl = (W - S(50)) // 2
        else:
            sb.configure(width=S(250))
            sb.pack_propagate(False)
            sb.pack(side="right", fill="y", before=self.leftside)
            wrapl = S(230)
        for w in (self.panel, self.panel2, self.condition):
            if int(w.cget("wraplength")):
                w.configure(wraplength=wrapl if w is not self.condition or
                            not tall else W - S(24))

    def set_status(self, text):
        self.status.config(text=text)

    def set_clock(self, text):
        self.turns.config(text=text)

    def set_condition(self, text):
        self.condition.config(text=text)

    def set_panel(self, first, second=None):
        """The side panel, in one column, or two (a phone held upright)."""
        self.panel.config(text="\n".join(first))
        if second is None:
            self.panel2.pack_forget()
            return
        self.panel2.config(text="\n".join(second))
        if not self.panel2.winfo_manager():
            self.panel2.pack(side="left", fill="x", expand=True, anchor="n",
                             padx=(S(10), S(10)), pady=(S(8), 0))

    def log_add(self, text, tag=None):
        log = self.log
        log.config(state="normal")
        log.insert("end", text + "\n", tag or ())
        n = int(log.index("end").split(".")[0])
        if n > 500:
            log.delete("1.0", "%d.0" % (n - 400))
        log.config(state="disabled")
        log.see("end")

    def log_clear(self):
        self.log.config(state="normal")
        self.log.delete("1.0", "end")
        self.log.config(state="disabled")

    def show_entry(self, focus):
        self.talkbar.pack(side="bottom", fill="x", before=self.log)
        self.prompt.config(text="Ask about:")
        self.entry.delete(0, "end")
        if focus:
            self.entry.focus_set()

    def set_prompt(self, text):
        self.prompt.config(text=text)

    def hide_entry(self):
        self.talkbar.pack_forget()
        self.canvas.focus_set()

    def take_entry(self):
        text = self.entry.get()
        self.entry.delete(0, "end")
        return text

    def after(self, ms, fn, *args):
        return self.root.after(ms, fn, *args)

    def after_idle(self, fn, *args):
        return self.root.after_idle(fn, *args)

    def cancel(self, job):
        self.root.after_cancel(job)

    def open_dialog(self):
        """Whether a dialog can open now (only one at a time)."""
        dlg = self.dialog
        try:
            if dlg is not None and dlg.winfo_exists():
                dlg.lift()
                return False
        except tk.TclError:
            pass
        return True

    def close_dialog(self, dlg=None):
        dlg = dlg or self.dialog
        if dlg is not None:
            try:
                dlg.destroy()
            except tk.TclError:
                pass
        if dlg is self.dialog:
            self.dialog = None
        # a tap on a dialog button can land on the map behind it
        self.tap_guard = time.time() + 0.6

    def grab(self, dlg):
        try:
            dlg.grab_set()
        except tk.TclError:
            pass

    def ask_form(self, title, form, done):
        """A dialog the game describes in form (see The form, above), which
        carries on from its own buttons, calling done(who) with what was
        chosen ({"name", "sex", and each choice's key}), or done(None) if
        cancelled: on Android (Pydroid) wait_window doesn't wait."""
        root = self.root
        if not self.open_dialog():
            return
        dlg = self.dialog = tk.Toplevel(root, bg=G.PANEL, padx=18, pady=14)
        dlg.title(title)
        dlg.transient(root)
        dlg.resizable(False, False)
        text, font = form["heading"]
        tk.Label(dlg, text=text, bg=G.PANEL, fg=G.ACCENT,
                 font=tkf(font)).pack(anchor="w")
        if form.get("subheading"):
            tk.Label(dlg, text=form["subheading"], bg=G.PANEL, fg=G.INK_DIM,
                     font=tkf(F("Helvetica", 11, "italic"))).pack(anchor="w")
        name = None
        sex = tk.StringVar(value=form.get("sex", ""))
        if form.get("name") is not None or form.get("sexes"):
            row = tk.Frame(dlg, bg=G.PANEL)
            row.pack(fill="x", pady=(10, 4))
        if form.get("name") is not None:
            if form.get("name_label", "Name:"):
                tk.Label(row, text=form.get("name_label", "Name:"),
                         bg=G.PANEL, fg=G.INK,
                         font=tkf(F("Helvetica", 13))).pack(side="left")
            name = tk.Entry(row, bg=G.LOG_BG, fg=G.INK, insertbackground=G.INK,
                            font=tkf(F(*MONO)), width=20,
                            highlightthickness=0)
            name.insert(0, form["name"])
            name.pack(side="left", padx=8)
        for s, label in form.get("sexes", ()):
            tk.Radiobutton(row, text=label, variable=sex, value=s, bg=G.PANEL,
                           fg=G.INK, selectcolor=G.LOG_BG,
                           activebackground=G.PANEL,
                           font=tkf(F("Helvetica", 12)),
                           command=lambda: show()).pack(side="left")
        cols = tk.Frame(dlg, bg=G.PANEL)
        cols.pack(fill="x")
        columns = []
        for n in range(1 + max([f.get("column", 0) for f in form["fields"]] +
                               [form.get("preview_column", 0)])):
            c = tk.Frame(cols, bg=G.PANEL)
            c.pack(side="left", anchor="n", padx=(0 if n == 0 else 14, 0))
            columns.append(c)
        right = tk.Frame(cols, bg=G.PANEL)
        right.pack(side="left", anchor="n", padx=(14, 0))
        small = F("Helvetica", form.get("size", 12))
        head = F("Helvetica", form.get("size", 12), "bold")
        var = {}                # choice key -> StringVar
        boxes = {}              # choice key -> (frame, values shown)
        lines = []              # (label, fn) refreshed by show()
        checks = {}             # item -> IntVar
        refresh = []

        def heading(parent, label, top):
            tk.Label(parent, text=label, bg=G.PANEL, fg=G.ACCENT,
                     font=tkf(head)).pack(anchor="w", pady=(top, 0))

        def fill_choice(f, who):
            frame, shown = boxes[f["key"]]
            values = f["values"](who) if callable(f["values"]) else \
                f["values"]
            if values == shown:
                return
            v = var[f["key"]]
            if v.get() not in values:
                v.set(values[0])
            for w in frame.winfo_children():
                w.destroy()
            if f.get("menu"):
                om = tk.OptionMenu(frame, v, *values,
                                   command=lambda _=None: show())
                om.config(bg=G.LOG_BG, fg=G.INK, highlightthickness=0,
                          activebackground=G.LOG_BG, font=tkf(small),
                          width=14, anchor="w")
                om["menu"].config(font=tkf(small))
                om.pack(side="left")
            else:
                for value in values:
                    tk.Radiobutton(frame, text=value, variable=v,
                                   value=value, bg=G.PANEL, fg=G.INK,
                                   selectcolor=G.LOG_BG,
                                   activebackground=G.PANEL,
                                   anchor="w", font=tkf(head if f.get("bold")
                                                        else small),
                                   command=lambda: show()).pack(fill="x")
            boxes[f["key"]] = (frame, list(values))
        top = {}
        preview = None
        if form.get("preview"):         # at the top of its column
            z = form.get("preview_zoom", 8)
            parent = columns[form.get("preview_column", 0)]
            preview = tk.Canvas(parent, width=16 * z, height=16 * z,
                                bg=G.LOG_BG, highlightthickness=0)
            preview.pack(anchor="w", pady=(0, 8))
            top[parent] = True
        for f in form["fields"]:
            parent = columns[f.get("column", 0)]
            pad = 8 if top.get(parent) else 0
            top[parent] = True
            kind = f["kind"]
            if kind == "choice":
                var[f["key"]] = tk.StringVar(value=f["default"])
                if f.get("menu"):
                    r = tk.Frame(parent, bg=G.PANEL)
                    r.pack(fill="x", pady=1)
                    tk.Label(r, text=f["label"], bg=G.PANEL, fg=G.INK,
                             font=tkf(small), width=f.get("label_width", 16),
                             anchor="w").pack(side="left")
                    frame = tk.Frame(r, bg=G.PANEL)
                    frame.pack(side="left")
                    top[parent] = False
                else:
                    heading(parent, f["label"], pad)
                    frame = tk.Frame(parent, bg=G.PANEL)
                    frame.pack(fill="x")
                boxes[f["key"]] = (frame, None)
                refresh.append(lambda who, f=f: fill_choice(f, who))
            elif kind == "points":
                heading(parent, f["label"], pad)
                for k in f["keys"]:
                    r = tk.Frame(parent, bg=G.PANEL)
                    r.pack(fill="x")
                    lab = tk.Label(r, bg=G.PANEL, fg=G.INK, font=tkf(F(*MONO)),
                                   width=f.get("width", 14), anchor="w")
                    lab.pack(side="left")
                    lines.append((lab, lambda who, k=k, f=f: f["line"](k)))
                    for d, t in ((-1, "-"), (1, "+")):
                        tk.Button(r, text=t, width=1,
                                  highlightbackground=G.PANEL,
                                  command=lambda k=k, d=d, f=f: (
                                      f["bump"](k, d), show())).pack(
                                          side="left")
            elif kind == "checks":
                heading(parent, f["label"], pad)
                for item, label, enabled in f["items"]:
                    v = checks[item] = tk.IntVar(value=int(f["on"](item)))
                    tk.Checkbutton(
                        parent, text=label, variable=v, bg=G.PANEL, fg=G.INK,
                        selectcolor=G.LOG_BG, activebackground=G.PANEL,
                        anchor="w", font=tkf(small),
                        state="normal" if enabled else "disabled",
                        command=lambda item=item, f=f: (
                            f["toggle"](item), show())).pack(fill="x")

                def sync(who, f=f):
                    for item, _, _ in f["items"]:
                        checks[item].set(int(f["on"](item)))
                refresh.append(sync)
            elif kind == "radios":      # a row of choices, not a column
                var[f["key"]] = tk.StringVar(value=f["default"])
                r = tk.Frame(parent, bg=G.PANEL)
                r.pack(anchor="w", pady=(pad, 0))
                for value, label in f["values"]:
                    tk.Radiobutton(r, text=label, variable=var[f["key"]],
                                   value=value, bg=G.PANEL, fg=G.INK,
                                   selectcolor=G.LOG_BG,
                                   activebackground=G.PANEL,
                                   font=tkf(small),
                                   command=lambda: show()).pack(side="left")
            elif kind == "text":
                lab = tk.Label(parent, bg=G.PANEL, fg=f.get("colour", G.INK),
                               font=tkf(f.get("font", F(*MONO))),
                               anchor="w", justify="left",
                               wraplength=S(f.get("wrap", 240)))
                lab.pack(fill="x", pady=(2, 2))
                lines.append((lab, f["fn"]))
        sheet_labels = []
        error = tk.Label(dlg, bg=G.PANEL, fg=G.BAD, font=tkf(small),
                         anchor="w")

        def current():
            who = {key: v.get() for key, v in var.items()}
            who.update(name=name.get() if name is not None else "",
                       sex=sex.get())
            return who

        def show():
            who = current()
            new = form.get("renamed", lambda w: None)(who)
            if new is not None and name is not None:
                name.delete(0, "end")
                name.insert(0, new)
            for fn in refresh:
                fn(who)
            who = current()
            for lab, fn in lines:
                lab.config(text=fn(who))
            if preview is not None:
                rows = form["preview"](who)
                z = int(preview.cget("width")) // 16
                img = tk.PhotoImage(width=16 * z, height=16 * z)
                img.put(G.LOG_BG, to=(0, 0, 16 * z, 16 * z))
                for y, row in enumerate(rows):
                    for x, c in enumerate(row):
                        if c:
                            img.put(c, to=(x * z, y * z, (x + 1) * z,
                                           (y + 1) * z))
                preview.image = img
                preview.delete("all")
                preview.create_image(0, 0, image=img, anchor="nw")
            parts = form["sheet"](who)
            while len(sheet_labels) < len(parts):
                lab = tk.Label(right, bg=G.PANEL, justify="left", anchor="w")
                lab.pack(fill="x", anchor="w", pady=(0, 8))
                sheet_labels.append(lab)
            for lab, (text, colour, font) in zip(sheet_labels, parts):
                lab.config(text=text, fg=colour, font=tkf(font),
                           wraplength=S(form.get("sheet_wrap", 360)))
            for lab in sheet_labels[len(parts):]:
                lab.config(text="")
            error.config(text="")

        def act(fn):
            new = fn(current())
            if isinstance(new, str) and name is not None:
                name.delete(0, "end")
                name.insert(0, new)
            elif isinstance(new, dict):
                for key, value in new.items():
                    var[key].set(value)
            show()

        def begin(_=None):
            who = current()
            problem = form.get("check", lambda w: None)(who)
            if problem:
                error.config(text=problem)
                return
            self.close_dialog(dlg)
            done(who)

        def cancel(_=None):
            self.close_dialog(dlg)
            done(None)
        show()
        error.pack(fill="x", pady=(8, 0))
        bar = tk.Frame(dlg, bg=G.PANEL)
        bar.pack(fill="x", pady=(4, 0))
        tk.Button(bar, text=form.get("begin", "Begin"), command=begin,
                  width=max(9, len(form.get("begin", "")) + 2),
                  highlightbackground=G.PANEL).pack(side="right")
        if form.get("cancel", True):
            tk.Button(bar, text="Cancel", command=cancel, width=9,
                      highlightbackground=G.PANEL).pack(side="right", padx=6)
        for n, (label, fn) in enumerate(form.get("actions", ())):
            tk.Button(bar, text=label, command=lambda fn=fn: act(fn),
                      width=max(10, len(label) + 2),
                      highlightbackground=G.PANEL).pack(
                          side="left", padx=(0 if n == 0 else 6, 0))
        dlg.bind("<Return>", begin)
        if form.get("cancel", True):
            dlg.bind("<Escape>", cancel)
            dlg.protocol("WM_DELETE_WINDOW", cancel)
        else:
            dlg.protocol("WM_DELETE_WINDOW", lambda: None)
        if name is not None:
            name.focus_set()
            name.select_range(0, "end")
        self.fit_dialog(dlg)
        dlg.geometry("+%d+%d" % (
            root.winfo_rootx() + max(0, (root.winfo_width() -
                                         dlg.winfo_reqwidth()) // 2),
            root.winfo_rooty() + max(0, min(40, (root.winfo_height() -
                                                 dlg.winfo_reqheight()) // 2))))
        self.grab(dlg)

    def dialog_shrunk(self):
        """Whether a dialog has the fonts shrunk to fit: leave them be."""
        return self.small_dialog is not None

    def fit_dialog(self, dlg):
        """Shrink a dialog that's too big for the window until it fits;
        everything goes back to its usual size when it closes."""
        root = self.root
        root.update_idletasks()
        self.game.fit()
        W, H = root.winfo_width(), root.winfo_height()
        if W < 100:
            return
        shrunk = False
        for _ in range(5):
            dlg.update_idletasks()
            k = min(1.0, (W - 8) / max(1, dlg.winfo_reqwidth()),
                    (H - 8) / max(1, dlg.winfo_reqheight()))
            if k >= 1.0:
                break
            shrunk = True
            set_fonts(UI[0] * k * 0.97)
            todo = [dlg]
            while todo:
                w = todo.pop()
                todo += w.winfo_children()
                try:
                    wl = int(w.cget("wraplength"))
                except (tk.TclError, ValueError):
                    continue
                if wl:
                    w.configure(wraplength=max(60, int(wl * k)))
        if shrunk:
            self.small_dialog = dlg

            def closed(e):
                if e.widget is dlg:
                    self.small_dialog = None
                    self.root.after_idle(self.game.fit, True)
            dlg.bind("<Destroy>", closed, add="+")

    def set_icon(self):
        set_window_icon(self.root)

    def run(self):
        self.root.mainloop()

    def close(self):
        self.root.destroy()
