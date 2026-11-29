"""tilerpg: the engine the tile RPGs share.

One adventurer on a map of squares, people to talk to by keyword, shops,
dungeons, synthesized sound and music, and tiles drawn in code, in Tk or
(for Android) Kivy.  The parts every game does the same way are here; a
game is a script that imports them, adds its own world, people and rules,
and replaces whatever it does differently.

A game's script, before anything else:

    sys.path.insert(0, os.path.dirname(os.path.realpath(__file__)))
    import tilerpg
    from tilerpg.core import ...            # what it uses
    tilerpg.use(globals())

The engine reads the game through G: G.PANEL, G.MUSIC, G.all_tiles and so
on are the game's own globals, looked up when they're used, so a game
defines them anywhere in its script.  What a game must define, the engine
reads where it needs it: TITLE, the window's title; the palette PANEL,
INK, ...; HELP, and PAGED, the overlays shown a page at a time (help is
one); MUSIC and MUSIC_CACHE; SAVE_FILE; all_tiles and SPRITES; ICON_NAME,
ICON_PNG and icon_art; Game and selftest.  These it may leave out, for
the defaults:

    BANNER        the title over the map (TITLE)
    BANNER_FONT   its font, (family, size, style) (Helvetica 16 bold)
    BUTTON_WIDTH  of the buttons under the map, in characters (6)
    PANEL_WRAP    pixels at which the side panel wraps, or None (230)
    MENU_SELECT   the colour behind the chosen line of a menu (#3a2a18)
    BOXED         overlays shown in a box, all at once (none)

Overriding: a game's class of the same name subclasses the engine's (class
Game(tilerpg.game.Game): ...), with just the methods it does differently
(tilerpg/game.py lists the ones made to be replaced); the engine makes
Game, TkShell, KivyShell, TkScreen, KivyScreen and Sound through G, so it
makes the game's. A module-level function a game redefines is the game's
own to call; the engine goes on calling its own, except where it reads it
through G.
"""

__all__ = ["G", "use"]

DEFAULTS = {
    "BANNER": lambda g: g.TITLE,
    "BANNER_FONT": lambda g: ("Helvetica", 16, "bold"),
    "BUTTON_WIDTH": lambda g: 6,
    "PANEL_WRAP": lambda g: 230,
    "MENU_SELECT": lambda g: "#3a2a18",
    "BOXED": lambda g: (),
}


MODULES = ("game", "tkshell", "kivyshell", "sound", "ui", "tiles", "art",
           "build", "core")


class Globals:
    """The game's globals, as attributes; its __dict__ is the game's.
    What the game doesn't define is the engine's: a setting's default, or
    the engine's own class or function of that name."""

    def __getattr__(self, name):
        if name in DEFAULTS:
            return DEFAULTS[name](self)
        import importlib
        for m in MODULES:
            mod = importlib.import_module("tilerpg." + m)
            if name in vars(mod):
                return vars(mod)[name]
        raise AttributeError("the game has no %s" % name)


G = Globals()


def use(game_globals):
    """Play the game whose globals() these are."""
    G.__dict__ = game_globals
