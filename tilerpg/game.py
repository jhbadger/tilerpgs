"""The game itself: the parts every tilerpg plays alike.

A game's Game subclasses this one.  Besides the rules of its own (moving,
fighting, talking, the world and its people), it fills in these, which
the engine calls; each has a default here unless it says otherwise:

    buttons()           the buttons under the map
    init_state(saved)   its own state, before the save is restored
    restore(g), new_game(who), saved_game()     the game, kept and resumed
                        (no defaults); saved_options(), can_save()
    key_actions()       what each key does (dict(super().key_actions(),
                        **keys({"f F": self.ready_fire, ...})))
    pad_actions()       what the gamepad's X, Y, LB and RB do
    overlay_key(k)      a key while a page is shown
    menu_items()        the menu's own items; STAY, MENU_ENDINGS and
                        can_open_menu() for the rest of it
    you_tile(), mob_tile(m), top_tile(x, y, m)  what's drawn on the map
    ending_colour()     the colour of the page that says how it ended
    map_area(), map_colour(a, x, y, t), map_label(a, x, y), map_you(a),
    map_title(a), MAP_LABEL_ZOOM                the map (M)
    next_page(), after_loss()                   closing a page
    place_companion()   whoever goes about with you, once the map's laid out

Settings it reads through G (MENU_SELECT, BOXED...) are in __init__.py.
"""

import datetime
import json
import queue
import random
import time
import zlib
from collections import deque

from . import G
from .core import ANDROID, DIRS, load_saved, MAX_ZOOM, wrap
from .tiles import tile_rgba
from .ui import (F, Gamepad, MONO, MOVE_KEYS, PAD_BUTTONS, PAD_DEADZONE,
                 PAD_HAT, PAD_STICK, S, TEXT_SIZES, UI)


def keys(table):
    """{"a A": fn, ...} -> {"a": fn, "A": fn, ...}: a line of a key table
    names every keysym that does the same thing."""
    out = {}
    for names, fn in table.items():
        for k in names.split():
            out[k] = fn
    return out


class Game:
    """The parts of the game that every tilerpg plays the same way.
    A game's Game subclasses this and adds, or replaces, the rest."""

    def __init__(self, shell):
        """The game, in the window shell (a TkShell or a KivyShell) gives
        it."""
        self.shell = shell
        self.sound = G.Sound()
        saved = load_saved()
        self.sound.muted = bool(saved.get("muted"))
        self.sound.music_off = bool(saved.get("music_off"))
        zoom = saved.get("zoom")
        self.zoom_d = zoom if zoom in range(-2, 3) else 0
        text = saved.get("text")
        self.text_k = text if text in TEXT_SIZES else 1.0
        self.scale = 3 if shell.screen_height() >= 1000 else 2
        self.tall = None
        self.fit_job = None
        self.screen = shell.build(self, self.buttons(), self.scale >= 3)
        self.load_images()
        self.shown = []
        self.frame = 0
        self.view = (0, 0)
        self.fx_token = 0
        self.overlay = None         # None, "map", "help", "sheet",
        self.overlay_text = None    # "journal", "won", "doom"...
        self.talk = None
        self.busy = False
        self.aim = None
        self.menu = None
        self.menu_rows = []
        self.walking = None
        self.visible = set()
        self.cache = {}
        self.flights = []           # shots in the air: (path, tile)
        self.init_state(saved)
        try:
            self.restore(saved["game"])
        except (KeyError, TypeError, ValueError, IndexError, zlib.error,
                AttributeError):
            self.shell.after(50, self.new_game)
        self.shell.after(300, self.sound.begin)     # once the map's up
        self.music_tick()
        self.animate()
        self.pad = Gamepad()
        self.pad_dir = None
        self.pad_axes = {}
        self.pad_poll()

    def buttons(self):
        """The buttons under the map: ((key, label, command), ...)."""
        return (("wait", "Wait", self.wait), ("map", "Map", self.toggle_map),
                ("menu", "Menu", self.action_menu))

    def init_state(self, saved):
        """The game's own state, before the saved game is restored (or a
        new one begun); saved is all that was saved, options and all."""

    def pad_poll(self):
        while True:
            try:
                kind, number, value = self.pad.events.get_nowait()
            except queue.Empty:
                break
            name = PAD_BUTTONS.get(number) if kind & 1 else None
            if name in ("left", "right", "up", "down"):
                self.pad_hold({"left": (-1, 0), "right": (1, 0),
                               "up": (0, -1), "down": (0, 1)}[name]
                              if value else None)
            elif name and value:
                self.pad_button(name)
            elif kind & 2 and number in PAD_STICK + PAD_HAT:
                self.pad_axes[number] = value
                held = None
                for ax, ay in (PAD_HAT, PAD_STICK):
                    vx, vy = self.pad_axes.get(ax, 0), self.pad_axes.get(ay, 0)
                    if max(abs(vx), abs(vy)) > PAD_DEADZONE:
                        held = ((1 if vx > 0 else -1, 0) if abs(vx) >= abs(vy)
                                else (0, 1 if vy > 0 else -1))
                        break
                if held != self.pad_dir:
                    self.pad_hold(held)
        self.shell.after(30, self.pad_poll)

    def pad_hold(self, d):
        self.pad_dir = d
        if d:
            self.pad_direction(d)
            self.shell.after(350, self.pad_repeat, d)

    def pad_repeat(self, d):
        if self.pad_dir == d:
            self.pad_direction(d)
            self.shell.after(160, self.pad_repeat, d)

    def pad_direction(self, d):
        self.walking = None
        if self.menu:
            self.menu_move(-1 if d in ((0, -1), (-1, 0)) else 1)
        elif self.busy or self.talk:
            pass
        elif self.overlay:
            self.close_overlay()
        elif self.aim:
            self.aimed(*d)
        else:
            self.move(*d)

    def animate(self):
        """Flip every animated square to its other frame."""
        self.frame ^= 1
        if self.shown and not self.overlay:
            scr = self.screen
            for idx, (base, top) in enumerate(self.shown):
                nb, nt = self.framed(base), self.framed(top)
                if (nb, nt) == (base, top):
                    continue
                self.shown[idx] = (nb, nt)
                if nb != base:
                    scr.cell(idx, 0, nb)
                if nt != top:
                    scr.cell(idx, 1, nt)
        self.shell.after(500, self.animate)

    def framed(self, name):
        if not name or name[0] == "~":
            return name
        root = name[:-2] if name.endswith("@1") else name
        return root + "@1" if self.frame and root in self.animated else root

    def music_tick(self):
        self.sound.tick()
        self.shell.after(100, self.music_tick)

    def load_images(self):
        """The tiles, darkened copies of the terrain for squares remembered
        but not seen, and an average colour of each for the map."""
        if hasattr(self.screen, "load_rgba"):       # Kivy: from the cache
            rgba, self.avg = tile_rgba()
            self.animated = {n for n in rgba if n + "@1" in rgba}
            self.tile_names = set(rgba)
            self.screen.load_rgba(rgba)
            self.screen.set_scale(self.scale)
            return
        tiles = G.all_tiles()
        self.avg = {}
        for name, px in tiles.items():
            if name.split("@")[0] in G.SPRITES:
                continue
            tot = [0, 0, 0]
            for r in px:
                for c in r:
                    for i in range(3):
                        tot[i] += int(c[1 + 2 * i:3 + 2 * i], 16)
            self.avg[name] = "#%02x%02x%02x" % tuple(v // 256 for v in tot)
        self.animated = {n for n in tiles if n + "@1" in tiles}
        self.tile_names = set(tiles)
        self.screen.load_tiles(tiles)
        self.screen.set_scale(self.scale)

    def tapped(self, ev):
        """A tap on the map, unless it's the tail of one on a dialog that
        just closed (on Android it can land on the map behind), or there's
        no game yet."""
        if time.time() < self.shell.tap_guard or \
                not getattr(self, "area", None):
            return
        self.on_tap(ev)

    def setup_world(self, seed):
        self.world = G.generate_world(seed)
        self.cache = {}

    def reset_view(self):
        self.overlay = None
        self.overlay_text = None
        self.end_talk()
        self.busy = False
        self.aim = None
        self.menu = None
        self.walking = None

    def quit(self):
        self.save()
        self.sound.stop_music()
        self.shell.close()

    def enter(self, area, pos, sound="door"):
        self.area = area
        self.pos = list(pos)
        if area.kind == "city":
            self.night_and_day()
        self.sound.play(sound)
        self.layout()
        self.save()

    def say(self, text, tag=None):
        self.shell.log_add(text, tag)

    @staticmethod
    def the(mob):
        return mob.name if mob.boss or mob.role or mob.name[0].isupper() \
            else "the " + mob.name

    def now(self):
        return G.START + datetime.timedelta(minutes=self.turn)

    def clock(self):
        t = self.now()
        return t.hour * 60 + t.minute

    def date_text(self):
        t = self.now()
        return "%s %02d:%02d (Day %d)" % (G.WEEKDAYS[self.day_no() % 7],
                                          t.hour, t.minute,
                                          self.day_no() + 1)

    def phase(self):
        h = self.now().hour
        return ("night" if h >= 21 or h < 5 else "dawn" if h < 7 else
                "dusk" if h >= 19 else "day")

    def night_and_day(self):
        """At night most townsfolk go home; they come out in the morning."""
        city = self.cache.get(("city",))
        if not city:
            return
        night = self.phase() == "night"
        here = getattr(self, "area", None)
        folk = [m for m in city.folk if not night or m.night_owl]
        city.mobs = [m for m in city.mobs if m not in city.folk or m in folk]
        for m in folk:
            if m not in city.mobs and not city.mob_at(m.x, m.y):
                city.mobs.append(m)
        if not night:
            px, py = self.pos if here is city else (-99, -99)
            city.mobs = [m for m in city.mobs if not m.hostile or m.boss
                         or abs(m.x - px) + abs(m.y - py) <= 6]

    def turn_page(self, d):
        """A page on in a long text box; False if there are no more that
        way."""
        n = getattr(self, "text_page", 0) + d
        if not 0 <= n < getattr(self, "text_pages_n", 1):
            return False
        self.text_page = n
        self.render()
        return True

    def close_overlay(self):
        if self.overlay in G.PAGED and self.turn_page(1):
            return
        if self.next_page():
            return
        if self.overlay == "lost" and self.after_loss():
            return
        if self.overlay in ("won", "doom"):
            self.action_menu()
            return
        self.overlay = None
        self.render()

    def next_page(self):
        """Turn to the next page of what's shown, where it's told a page
        at a time (an ending, say): True if there was one."""
        return False

    def after_loss(self):
        """Closing the page that says you've lost: True if that starts
        something (a new game, or whoever carries on), False just to
        close it."""
        return False

    def place_companion(self):
        """Put whoever goes about with you beside you, once the map's laid
        out (none, here)."""

    def ready(self):
        return bool(getattr(self, "area", None)) and not (
            self.busy or self.talk or self.overlay or self.menu)

    def bump(self):
        self.say("Blocked.", "info")
        self.sound.play("bump")

    @staticmethod
    def floor_spots(a):
        if not hasattr(a, "floor_cache"):
            a.floor_cache = [(x, y) for y in range(a.h) for x in range(a.w)
                             if a.grid[y][x] == "dfloor"]
        return a.floor_cache

    def drift(self, mob):
        if random.random() < 0.3:
            sx, sy = random.choice(DIRS)
            if self.can_go(mob, mob.x + sx, mob.y + sy):
                mob.x += sx
                mob.y += sy

    def wander(self, mob):
        if mob.roam is None or random.random() > 0.3:
            return
        dx, dy = random.choice(DIRS)
        x, y = mob.x + dx, mob.y + dy
        a = self.area
        if (a.inside(x, y) and a.grid[y][x] in mob.roam
                and not a.mob_at(x, y) and [x, y] != self.pos
                and not any((x + ex, y + ey) in a.links for ex, ey in DIRS)
                and (mob.home is None or abs(x - mob.home[0]) +
                     abs(y - mob.home[1]) <= 5)):
            mob.x, mob.y = x, y

    def door_of(self, sid):
        city = self.get_area(("city",))
        for pos, link in city.links.items():
            if link == ("bld", sid):
                return pos[0], pos[1] + 1
        return city.start

    def fly(self, path, tile):
        """A zap or a blob of goop crossing the squares between: drawn a
        square every 25 ms, one after another, while the game goes on."""
        self.flights.append((list(path[:12]), tile))
        if len(self.flights) == 1:
            self.fly_step()

    def fly_step(self):
        while self.flights and not self.flights[0][0]:
            self.flights.pop(0)
        if not self.flights:
            self.screen.sprite("missile", 0, 0, None)
            return
        path, tile = self.flights[0]
        x, y = path.pop(0)
        cols, rows, ox, oy, ts = self.view
        i = x - self.pos[0] + cols // 2
        j = y - self.pos[1] + rows // 2
        if 0 <= i < cols and 0 <= j < rows:
            self.screen.sprite("missile", ox + i * ts, oy + j * ts, tile)
        self.shell.after(25, self.fly_step)

    @staticmethod
    def line_path(a, b):
        (x0, y0), (x1, y1) = a, b
        n = max(abs(x1 - x0), abs(y1 - y0))
        return [(x0 + round((x1 - x0) * k / n), y0 + round((y1 - y0) * k / n))
                for k in range(1, n + 1)] if n else []

    def bed_spot(self, area):
        for y in range(area.h):
            for x in range(area.w):
                if area.grid[y][x] == "bed" and y + 1 < area.h and \
                        area.grid[y + 1][x] in G.INSIDE_FLOOR:
                    return x, y + 1
        return area.start

    def learn(self, cid, quiet=False):
        if cid in self.clues:
            return
        self.clues.append(cid)
        if not quiet:
            self.say("(Your journal has a new entry. J reads it.)", "quest")
            self.sound.play("gold")

    def npc_say(self, mob, text):
        text = G.fill(text, self.world)
        self.say("%s: %s" % (self.speaker(mob), text), "talk")
        self.hear(text)

    def closed(self, mob):
        return False

    def choose_words(self, w):
        self.say("> " + (w or "nothing"), "you")
        self.converse(w.lower())
        self.talk_menu()

    def end_talk(self):
        self.menu = None
        self.talk = None
        self.shell.hide_entry()
        if getattr(self, "p", None) and getattr(self, "area", None):
            self.render()

    def on_entry(self, ev=None):
        text = self.shell.take_entry().strip()
        if not self.talk:
            return
        if not text and self.menu:
            self.menu_pick()            # the word the arrow keys chose
            return
        self.menu = None
        self.say("> " + (text or "bye"), "you")
        self.converse(text.lower())
        self.talk_menu()

    def list_offers(self, mob):
        if self.closed(mob):
            self.npc_say(mob, "We're closed!")
            return
        offers = self.offers(mob)
        if not offers:
            self.npc_say(mob, "I've got nothing else you'd want.")
            return
        self.npc_say(mob, "Here's what we've got.")
        self.talk["mode"] = "buy"

    def give_errand(self, mob):
        for e in self.world["errands"]:
            if e["giver"] == mob.role:
                mob.errand = e

    def open_menu(self, title, items, cancel=None):
        self.menu = {"title": title, "items": items, "sel": 0,
                     "cancel": cancel}
        self.render()

    def menu_move(self, d):
        m = self.menu
        m["sel"] = (m["sel"] + d) % len(m["items"])
        self.render()

    def menu_pick(self, i=None):
        if i in ("up", "down"):
            m = self.menu
            page = m.get("page", 1)
            m["sel"] = max(0, min(len(m["items"]) - 2, m["sel"] + (
                page if i == "down" else -page)))
            self.render()
            return
        m, self.menu = self.menu, None
        self.render()
        m["items"][m["sel"] if i is None else i][1]()

    def menu_cancel(self):
        m, self.menu = self.menu, None
        self.render()
        if m["cancel"]:
            m["cancel"]()

    def close_won(self):
        self.overlay = None
        self.render()

    def on_tap(self, ev):
        self.walking = None
        if not self.shown:
            return
        if self.menu:
            for x0, y0, x1, y1, i in self.menu_rows:
                if x0 <= ev.x <= x1 and y0 <= ev.y <= y1:
                    self.menu_pick(i)
                    return
            if not self.talk:
                self.menu_cancel()
            return
        if self.busy or self.talk:
            return
        if self.overlay:
            self.close_overlay()
            return
        cols, rows, ox, oy, ts = self.view
        tx = self.pos[0] - cols // 2 + (ev.x - ox) // ts
        ty = self.pos[1] - rows // 2 + (ev.y - oy) // ts
        dx, dy = tx - self.pos[0], ty - self.pos[1]
        step = ((1 if dx > 0 else -1, 0) if abs(dx) >= abs(dy)
                else (0, 1 if dy > 0 else -1))
        if self.aim:
            if (dx, dy) == (0, 0):
                self.aim = None
                self.say("Never mind.", "info")
            else:
                self.aimed(*step)
        elif (dx, dy) == (0, 0):
            self.wait()
        elif abs(dx) + abs(dy) == 1:
            self.move(dx, dy)
        else:
            self.walk_to(tx, ty)

    def passable(self, x, y, goal):
        a = self.area
        if not a.inside(x, y):
            return False
        if (x, y) == goal:
            return True
        m = a.mob_at(x, y)
        if (m and not m.ally) or (x, y) in a.links:
            return False
        return self.can_stand(x, y) and a.grid[y][x] not in (
            "stairs_up", "stairs_down", "exit")

    def walk_to(self, tx, ty):
        start, goal = tuple(self.pos), (tx, ty)
        prev = {start: None}
        q = deque([start])
        while q and goal not in prev:
            x, y = q.popleft()
            if abs(x - start[0]) + abs(y - start[1]) > 50:
                continue
            for dx, dy in DIRS:
                n = (x + dx, y + dy)
                if n not in prev and self.passable(n[0], n[1], goal):
                    prev[n] = (x, y)
                    q.append(n)
        if goal not in prev:
            self.say("You can't find a way there.", "info")
            return
        path = []
        while goal != start:
            path.append(goal)
            goal = prev[goal]
        self.walking = path[::-1]
        self.walk_area = self.area
        self.walk_seen = self.hostiles_in_view()
        self.walk_step()

    def hostiles_in_view(self):
        return {id(m) for m in self.area.mobs
                if m.hostile and (m.x, m.y) in self.visible}

    def walk_step(self):
        if (not self.walking or not self.ready()
                or self.area is not self.walk_area):
            self.walking = None
            return
        before = tuple(self.pos)
        x, y = self.walking.pop(0)
        self.move(x - before[0], y - before[1])
        if tuple(self.pos) != (x, y):
            # a fast step may have gone further along the path
            while self.walking and tuple(self.pos) != (x, y):
                x, y = self.walking.pop(0)
            if tuple(self.pos) != (x, y):
                self.walking = None
                return
        if self.hostiles_in_view() - self.walk_seen:
            self.walking = None
            return
        if self.walking:
            self.shell.after(90, self.walk_step)

    def wait(self):
        if not self.ready():
            return
        if self.p["held"]:
            self.p["held"] -= 1
        self.say("You wait.", "info")
        self.end_turn()

    def layout(self):
        if not getattr(self, "area", None):
            return
        scr = self.screen
        scale = self.auto_scale()
        if scale != self.scale:
            self.scale = scale
            scr.set_scale(scale)
        ts = 16 * self.scale
        W, H = scr.size()
        W, H = max(W, ts * 5), max(H, ts * 5)
        cols, rows = W // ts, H // ts
        cols -= 1 - cols % 2
        rows -= 1 - rows % 2
        ox, oy = (W - cols * ts) // 2, (H - rows * ts) // 2
        self.view = (cols, rows, ox, oy, ts)
        scr.grid(cols, rows, ox, oy, ts)
        self.shown = [(None, None)] * (cols * rows)
        self.place_companion()
        self.render()

    @staticmethod
    def line_clear(a, x0, y0, x1, y1):
        dx, dy = abs(x1 - x0), -abs(y1 - y0)
        sx, sy = (1 if x0 < x1 else -1), (1 if y0 < y1 else -1)
        err = dx + dy
        x, y = x0, y0
        while (x, y) != (x1, y1):
            if (x, y) != (x0, y0) and a.grid[y][x] in a.opaque:
                return False
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x += sx
            if e2 <= dx:
                err += dx
                y += sy
        return True

    def compute_visible(self):
        a = self.area
        cols, rows = self.view[0], self.view[1]
        px, py = self.pos
        r = self.light_radius()
        r2 = r * r if r else None
        lit = getattr(a, "lit", set()) if r else set()
        vis = set()
        for y in range(max(0, py - rows // 2), min(a.h, py + rows // 2 + 1)):
            for x in range(max(0, px - cols // 2),
                           min(a.w, px + cols // 2 + 1)):
                if r2 and (x - px) ** 2 + (y - py) ** 2 > r2 and \
                        (x, y) not in lit:
                    continue
                if self.line_clear(a, px, py, x, y):
                    vis.add((x, y))
                    a.seen[y * a.w + x] = 1
        return vis

    def flash(self, x, y, tile="hit"):
        cols, rows, ox, oy, ts = self.view
        i = x - self.pos[0] + cols // 2
        j = y - self.pos[1] + rows // 2
        if not (0 <= i < cols and 0 <= j < rows):
            return
        self.fx_token += 1
        token = self.fx_token
        self.screen.sprite("fx", ox + i * ts, oy + j * ts, tile)

        def hide():
            if token == self.fx_token:
                self.screen.sprite("fx", 0, 0, None)
        self.shell.after(160, hide)

    def draw_paged(self, text):
        """A text box too long for the screen, a page at a time."""
        if getattr(self, "paged_for", None) != self.overlay:
            self.paged_for, self.text_page = self.overlay, 0
        pages = self.text_pages(text)
        self.text_pages_n = len(pages)
        self.text_page = min(self.text_page, len(pages) - 1)
        body = pages[self.text_page]
        if len(pages) > 1:
            body += "\n\n(Page %d of %d. %s)" % (
                self.text_page + 1, len(pages),
                "Tap or Space for more, Left to go back" if self.text_page
                < len(pages) - 1 else "Tap or Space to close, Left to "
                "go back")
        self.draw_text_box(body)

    def text_pages(self, text):
        """Split text into pages that fit the screen, between paragraphs
        where it can."""
        W, H = self.screen.size()
        lh = max(1, self.screen.linespace(F(*MONO)))
        room = max(6, int((H - 40) / lh) - 3)      # less the page footer
        paras, cur = [], []
        for line in text.split("\n"):
            if line.strip():
                cur.append(line)
            elif cur:
                paras.append(cur)
                cur = []
        if cur:
            paras.append(cur)
        pages, page = [], []
        for para in paras:
            while len(para) > room:                 # too long for any page
                if page:
                    pages.append(page)
                    page = []
                pages.append(para[:room])
                para = para[room:]
            if page and len(page) + 1 + len(para) > room:
                pages.append(page)
                page = []
            page = page + ([""] if page else []) + para
        if page:
            pages.append(page)
        return ["\n".join(p) for p in pages] or [""]

    def draw_text_box(self, text, color=None):
        color = color or G.INK
        scr = self.screen
        W, H = scr.size()
        w, h = scr.text_size(text, F(*MONO))
        x0, y0 = (W - w) / 2, (H - h) / 2
        scr.rect(x0 - 20, y0 - 16, x0 + w + 20, y0 + h + 16, fill=G.PANEL,
                 outline=G.ACCENT, width=2)
        scr.text(W / 2, H / 2, text, F(*MONO), color)

    def draw_text_box_beside(self, text, picture, color=None):
        """The box draw_text_box draws, with picture (rows of "#rrggbb"
        colours: a doll, say) to the left of the words, as big as fits, up
        to six times; just the words if there's no room for it."""
        scr = self.screen
        W, H = scr.size()
        font = F(*MONO)
        w, h = scr.text_size(text, font)
        pw, ph = len(picture[0]), len(picture)
        gap = 24
        z = max(1, min(6, (H - 60) // ph, (W - 80 - w - gap) // pw))
        if z < 2:
            return Game.draw_text_box(self, text, color)
        bh = max(h, ph * z)
        x0 = (W - (pw * z + gap + w)) / 2
        y0 = (H - bh) / 2
        scr.rect(x0 - 20, y0 - 16, x0 + pw * z + gap + w + 20, y0 + bh + 16,
                 fill=G.PANEL, outline=G.ACCENT, width=2)
        dy = y0 + (bh - ph * z) / 2
        scr.map_image(picture, z, x0, dy)
        scr.rect(x0 - 3, dy - 3, x0 + pw * z + 3, dy + ph * z + 3,
                 outline=G.ACCENT, width=1)
        scr.text(x0 + pw * z + gap, y0 + (bh - h) / 2, text, font,
                 color or G.INK, anchor="nw")

    def toggle_map(self):
        if self.busy or self.talk:
            return
        self.overlay = None if self.overlay == "map" else "map"
        self.render()

    def show_help(self):
        if self.busy or self.talk:
            return
        self.overlay = None if self.overlay == "help" else "help"
        self.render()

    def zoom(self, d):
        z = max(-2, min(2, self.zoom_d + d))
        if z != self.zoom_d:
            self.zoom_d = z
            self.layout()

    def auto_scale(self):
        """Tiles big enough that the shorter side of the map shows about
        thirteen, plus however far the player has zoomed."""
        short = min(self.screen.size())
        return max(1, min(MAX_ZOOM, round(short / (16 * 13)) + self.zoom_d))

    def on_resize(self):
        if self.fit_job is not None:
            self.shell.cancel(self.fit_job)
        self.fit_job = self.shell.after(80, self.fit)

    def fit(self, force=False):
        """Scale the fonts, the side panel and the buttons to the window:
        a wide window has the panel at the side and one row of buttons, a
        tall one (a phone held upright) the panel underneath and two."""
        self.fit_job = None
        if self.shell.dialog_shrunk() and not force:
            return
        W, H = self.shell.window_size()
        if W < 100 or H < 100:
            return
        tall = H > W * 1.15
        u = min(W / 620, H / 1000) if tall else min(W / 1000, H / 740)
        u = max(0.6, min(4.0, u)) * self.text_k
        if not force and abs(u - UI[0]) < 0.02 and \
                tall == getattr(self, "tall", None):
            return
        self.tall = tall
        self.shell.set_ui_scale(u)
        self.shell.arrange(tall, W)
        if hasattr(self, "panel_lines"):
            self.show_panel(self.panel_lines)
        self.layout()

    def show_panel(self, lines):
        """The side panel: one column beside the map, or two underneath it
        on a phone held upright, split at the blank line nearest halfway."""
        self.panel_lines = lines
        if not self.tall or len(lines) < 8:
            self.shell.set_panel(lines)
            return
        mid = len(lines) // 2
        cuts = [i for i, line in enumerate(lines) if not line.strip()]
        cut = min(cuts, key=lambda i: abs(i - mid)) if cuts else mid
        if abs(cut - mid) > len(lines) // 4:
            cut = mid
        first, second = lines[:cut], lines[cut:]
        while second and not second[0].strip():
            second = second[1:]
        self.shell.set_panel(first, second)

    def text_size(self, d):
        i = TEXT_SIZES.index(self.text_k) + d
        if 0 <= i < len(TEXT_SIZES):
            self.text_k = TEXT_SIZES[i]
            self.fit(True)
            self.say("(Text size %d%%.)" % round(self.text_k * 100), "info")

    def toggle_mute(self):
        self.sound.muted = not self.sound.muted
        self.render_chrome()

    def toggle_music(self):
        self.sound.music_off = not self.sound.music_off
        self.sound.tick()
        self.render_chrome()

    def day_no(self):
        return (self.now() - G.START.replace(hour=0)).days

    def can_stand(self, x, y):
        return self.area.grid[y][x] in G.WALKABLE

    def out_step(self):
        p = self.p
        if self.overlay:
            self.busy = False
            return
        if p["out"] <= 0:
            self.busy = False
            self.come_to()
            return
        self.busy = False
        self.end_turn()             # still out: nothing hits you now
        p["out"] -= 1
        if not self.overlay:
            self.busy = True
            self.shell.after(250, self.out_step)
        else:
            self.busy = False

    def active_event(self, eid):
        return eid in self.st["events"]

    def wait_for(self, minutes):
        if any(m.hostile and abs(m.x - self.pos[0]) + abs(
                m.y - self.pos[1]) <= 5 for m in self.area.mobs):
            self.say("Not with that about.", "bad")
            return
        self.pass_time(minutes)
        if self.overlay:
            return
        self.refresh_people()
        self.say("It's %s." % self.date_text(), "info")
        self.render()

    def draw_menu(self):
        scr, m = self.screen, self.menu
        W, H = scr.size()
        size = 16 if ANDROID else 14
        f, bold = F("Helvetica", size), F("Helvetica", size, "bold")
        rh = scr.linespace(f) + S(16 if ANDROID else 10)
        labels = [label for label, _ in m["items"]]
        title = m["title"]
        tw = scr.measure(bold, title)
        bw = min(W - 20, max([scr.measure(f, t) for t in labels] +
                             [tw]) + 40)
        if tw > bw - 40:
            title = "\n".join(wrap(title, max(20, len(title) * (bw - 40) //
                                              tw)))
        th = (title.count("\n") + 1) * rh
        fit = max(1, (H - 2 * rh - th) // rh)
        n_items = len(labels)
        if n_items <= fit:
            shown = list(enumerate(labels))
        else:
            # Too long for the screen: a scrolling window, with arrows to
            # tap, and the last item (Bye, Nothing, Quit) always in view.
            page = max(1, fit - 3)
            m["page"] = page
            first = max(0, min(m["sel"] - page // 2, n_items - 1 - page))
            shown = [("up", "▲ more" if first else "")] + \
                [(i, labels[i]) for i in range(first, first + page)] + \
                [("down", "▼ more" if first + page < n_items - 1
                  else ""), (n_items - 1, labels[-1])]
        bh = len(shown) * rh + th + 16
        x0, y0 = (W - bw) // 2, max(8, (H - bh) // 2)
        scr.rect(x0, y0, x0 + bw, y0 + bh, fill=G.PANEL, outline=G.ACCENT,
                 width=2)
        scr.text(x0 + 20, y0 + 8 + th // 2, title, bold, G.ACCENT,
                 anchor="w")
        self.menu_rows = []
        for n, (i, label) in enumerate(shown):
            ry = y0 + 8 + th + n * rh
            if i == m["sel"]:
                scr.rect(x0 + 6, ry, x0 + bw - 6, ry + rh,
                         fill=G.MENU_SELECT)
            if isinstance(i, str):
                if label:
                    scr.text(x0 + bw // 2, ry + rh // 2, label, f, G.ACCENT)
                    self.menu_rows.append((x0, ry, x0 + bw, ry + rh, i))
                continue
            scr.text(x0 + 20, ry + rh // 2, label, f, G.INK, anchor="w")
            self.menu_rows.append((x0, ry, x0 + bw, ry + rh, i))

    def pad_button(self, name):
        self.walking = None
        if self.busy or not getattr(self, "area", None):
            return
        if self.menu:
            if name == "a":
                self.menu_pick()
            elif name == "b":
                self.menu_cancel()
            return
        if self.talk:
            return
        if self.overlay:
            if name == "start":
                self.action_menu()
            else:
                self.close_overlay()
            return
        if self.aim:
            if name == "b":
                self.aim = None
                self.say("Never mind.", "info")
            return
        self.pad_actions().get(name, lambda: None)()

    def pad_actions(self):
        """What the gamepad's buttons do when nothing is open: name -> fn.
        A waits, View shows the map and Start opens the menu; a game adds
        X, Y, LB and RB."""
        return {"a": self.wait, "view": self.toggle_map,
                "start": self.action_menu}

    def on_key(self, ev):
        if self.talk and self.menu and not self.busy and \
                not ev.state & 0x0C:
            # Talking: the arrow keys choose a word, Return says it.
            # (Return in the box where you type is on_entry's.)
            k = ev.keysym
            if k in ("Up", "KP_Up", "Down", "KP_Down"):
                self.menu_move(-1 if k.endswith("Up") else 1)
                return
            if k in ("Return", "KP_Enter"):
                self.menu_pick()
                return
        k = ev.keysym
        if self.talk and k == "Escape":
            self.end_talk()
            return
        if self.talk or self.busy or ev.state & 0x0C or \
                not getattr(self, "area", None):
            return
        self.walking = None
        if self.menu:
            k = k[3:] if k.startswith("KP_") else k
            if k in ("Up", "w", "Left", "a"):
                self.menu_move(-1)
            elif k in ("Down", "s", "Right", "d", "Tab"):
                self.menu_move(1)
            elif k in ("Return", "space", "KP_Enter"):
                self.menu_pick()
            elif k.isdigit() and 1 <= int(k) <= len(self.menu["items"]):
                self.menu_pick(int(k) - 1)
            elif not self.menu.get("locked"):
                self.menu_cancel()
            return
        if self.overlay:
            self.overlay_key(k)
            return
        if self.aim:
            if k in MOVE_KEYS:
                self.aimed(*MOVE_KEYS[k])
            else:
                self.aim = None
                self.say("Never mind.", "info")
            return
        if k in MOVE_KEYS:
            self.move(*MOVE_KEYS[k])
            return
        act = self.key_actions().get(k)
        if act:
            act()

    def overlay_key(self, k):
        """A key while a page (help, the map, the end...) is shown."""
        if self.overlay in G.PAGED:
            if k in ("Left", "Up", "Prior", "BackSpace", "KP_Left",
                     "KP_Up", "KP_Prior", "a", "w"):
                self.turn_page(-1)
                return
            if k == "Escape" or (self.overlay == "help" and k in (
                    "question", "slash", "?", "/", "h", "H", "F1")):
                self.overlay = None
                self.render()
                return
        if self.overlay in ("won", "doom", "lost") and k in ("n", "N"):
            self.new_game()
        elif self.overlay not in ("won", "doom", "lost") or k in (
                "Return", "space", "KP_Enter", "Escape"):
            self.close_overlay()

    def key_actions(self):
        """What each key does when nothing is open, after the keys that
        move: keysym -> fn().  A game adds its own (see keys())."""
        return keys({
            "e E": self.search,
            "u U": self.use_menu,
            "space period KP_5": self.wait,
            "i I": self.show_sheet,
            "m M": self.toggle_map,
            "j J": self.journal,
            "question slash ? / h H F1": self.show_help,
            "v V": self.toggle_mute,
            "b B": self.toggle_music,
            "plus equal + = KP_Add": lambda: self.zoom(1),
            "minus underscore - _ KP_Subtract": lambda: self.zoom(-1),
            "n N": self.ask_new_game,
        })

    def render(self):
        if not self.shown or not getattr(self, "area", None) or \
                not getattr(self, "p", None):
            return
        scr, a = self.screen, self.area
        cols, rows = self.view[0], self.view[1]
        px, py = self.pos
        self.visible = vis = self.compute_visible()
        dim = a.dark or self.light_radius() is not None
        mobs = {(m.x, m.y): m for m in a.mobs}
        x0, y0 = px - cols // 2, py - rows // 2
        me = self.you_tile()
        for j in range(rows):
            y = y0 + j
            for i in range(cols):
                x = x0 + i
                base = top = None
                if a.inside(x, y):
                    t = a.grid[y][x]
                    if (x, y) in vis:
                        base = self.framed(a.skin.get(t, t))
                        top = self.top_tile(x, y, mobs.get((x, y)))
                    elif dim and a.seen[y * a.w + x]:
                        base = "~" + a.skin.get(t, t)
                elif a.edge:
                    base = self.framed(a.edge)
                if x == px and y == py:
                    top = me
                top = self.framed(top)
                idx = j * cols + i
                old = self.shown[idx]
                if old == (base, top):
                    continue
                self.shown[idx] = (base, top)
                if base != old[0]:
                    scr.cell(idx, 0, base)
                if top != old[1]:
                    scr.cell(idx, 1, top)
        scr.clear_overlay()
        if self.overlay not in G.PAGED:
            self.paged_for = None
        if self.overlay == "map":
            self.draw_map()
        elif self.overlay == "help":
            self.draw_paged(G.HELP)
        elif self.overlay in G.PAGED:
            self.draw_paged(self.overlay_text)
        elif self.overlay in G.BOXED:
            self.draw_text_box(self.overlay_text)
        elif self.overlay in ("won", "doom", "lost"):
            self.draw_text_box(self.overlay_text, self.ending_colour())
        if self.menu:
            self.draw_menu()
        self.render_chrome()

    def you_tile(self):
        """The tile you are drawn with."""
        return "you"

    def top_tile(self, x, y, m):
        """What's drawn over the ground at x, y, where you can see it: the
        mob m there (or None), or what lies there."""
        return self.mob_tile(m) if m else self.area.items.get((x, y))

    def mob_tile(self, m):
        """The tile a mob is drawn with."""
        return m.tile

    def ending_colour(self):
        """The colour of the page that says how it ended."""
        return G.ACCENT if self.overlay == "won" else G.BAD

    MAP_LABEL_ZOOM = 9      # below this zoom the map's labels are smaller

    def draw_map(self):
        scr = self.screen
        W, H = scr.size()
        a = self.map_area()
        rows = []
        for y in range(a.h):
            row = []
            for x in range(a.w):
                if not a.seen[y * a.w + x]:
                    row.append("#000000")
                else:
                    row.append(self.map_colour(a, x, y, a.grid[y][x]))
            rows.append(row)
        z = max(1, min((W - 20) // a.w, (H - 50) // a.h))
        scr.rect(0, 0, W, H, fill="#000000")
        mx, my = (W - a.w * z) // 2, (H - a.h * z) // 2 + 10
        scr.map_image(rows, z, mx, my)
        small = F("Helvetica", 9 if z < self.MAP_LABEL_ZOOM else 11)
        for (x, y), name in a.labels.items():
            if a.seen[y * a.w + x] and self.map_label(a, x, y):
                scr.text(mx + (x + 0.5) * z, my + y * z - 2,
                         name.replace("the ", "", 1), small, "#ffffff",
                         anchor="s")
        px, py = self.map_you(a)
        scr.rect(mx + px * z - 2, my + py * z - 2, mx + (px + 1) * z + 2,
                 my + (py + 1) * z + 2, outline="#ffff00", width=2)
        scr.text(W / 2, my - 14, self.map_title(a), F(*MONO), G.ACCENT)

    def map_area(self):
        """The area the map shows."""
        return self.get_area(("city",))

    def map_colour(self, a, x, y, t):
        """The colour of a square of the map you've seen, of terrain t."""
        return self.avg[t]

    def map_label(self, a, x, y):
        """Whether the map shows the label at x, y (once it's been seen)."""
        return True

    def map_you(self, a):
        """Where you are, on the map of a."""
        if self.area is a:
            return self.pos
        return self.city_pos or a.start

    def map_title(self, a):
        """The line over the map."""
        return "%s   (any key closes)" % a.name

    def save(self):
        """The options, and the game if there's one going, to SAVE_FILE."""
        data = {"muted": self.sound.muted, "music_off": self.sound.music_off,
                "zoom": self.zoom_d, "text": self.text_k}
        data.update(self.saved_options())
        if getattr(self, "p", None) and getattr(self, "area", None) and \
                self.can_save():
            data["game"] = self.saved_game()
        try:
            with open(G.SAVE_FILE, "w") as f:
                json.dump(data, f)
        except OSError:
            pass

    def saved_options(self):
        """The game's own options to save, beside the engine's."""
        return {}

    def can_save(self):
        """Whether the game in progress is worth saving now."""
        return True

    def saved_game(self):
        """The game in progress, for restore() to take up again."""
        raise NotImplementedError

    MENU_ENDINGS = ("won", "doom")  # where the menu offers only a new game
    STAY = None     # the menu's item for playing on after you've won

    def action_menu(self):
        if self.busy or self.talk or not self.can_open_menu():
            return
        if self.overlay not in self.MENU_ENDINGS:
            self.overlay = None
        if self.overlay in self.MENU_ENDINGS:
            items = [("New game", self.new_game), ("Quit", self.quit)]
            if self.overlay == "won" and self.STAY:
                items.insert(1, (self.STAY, self.close_won))
        else:
            items = self.menu_items() + [
                ("Zoom in", lambda: self.zoom(1)),
                ("Zoom out", lambda: self.zoom(-1)),
                ("Bigger text", lambda: self.text_size(1)),
                ("Smaller text", lambda: self.text_size(-1)),
                ("Sound effects %s" % ("on" if self.sound.muted else "off"),
                 self.toggle_mute),
                ("Music %s" % ("on" if self.sound.music_off else "off"),
                 self.toggle_music),
                ("New game", self.ask_new_game), ("Quit", self.quit)]
        self.open_menu(G.TITLE, items)

    def can_open_menu(self):
        """Whether the menu may open now (not in the middle of something)."""
        return True

    def menu_items(self):
        """The menu's own items, before zoom, text size, sound, music, a
        new game and quitting: [(label, fn), ...]."""
        return [("Help", self.show_help), ("Map", self.toggle_map)]
