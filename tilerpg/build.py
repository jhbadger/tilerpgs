"""Packaging: the icon, a macOS app, an Android project, and main()."""

import math
import os
import plistlib
import shutil
import struct
import sys
import zlib

from . import G
from .core import tk


def icon_mix(a, b, t):
    t = min(max(t, 0.0), 1.0)
    return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))


def icon_rr(x, y, x0, y0, x1, y1, r):
    """True inside the rounded rectangle (x0,y0)-(x1,y1) with corner radius r."""
    cx = min(max(x, x0 + r), x1 - r)
    cy = min(max(y, y0 + r), y1 - r)
    return math.hypot(x - cx, y - cy) <= r


def icon_sample(x, y):
    """RGB of the icon at (x, y) in the unit square, or None (transparent)."""
    if not icon_rr(x, y, 0.0, 0.0, 1.0, 1.0, 0.2):
        return None
    return G.icon_art(x, y)


def icon_render_png(size):
    n = 4 if size <= 256 else 2
    rows = []
    for py in range(size):
        row = bytearray([0])                     # PNG filter type 0
        for px in range(size):
            ra = ga = ba = aa = 0
            for sy in range(n):
                for sx in range(n):
                    c = icon_sample((px + (sx + 0.5) / n) / size,
                                    (py + (sy + 0.5) / n) / size)
                    if c:
                        ra += c[0]
                        ga += c[1]
                        ba += c[2]
                        aa += 1
            if aa:
                row += bytes((ra // aa, ga // aa, ba // aa,
                              255 * aa // (n * n)))
            else:
                row += b"\0\0\0\0"
        rows.append(bytes(row))

    def chunk(tag, data):
        return (struct.pack(">I", len(data)) + tag + data +
                struct.pack(">I", zlib.crc32(tag + data) & 0xffffffff))
    return (b"\x89PNG\r\n\x1a\n" +
            chunk(b"IHDR", struct.pack(">IIBBBBB", size, size, 8, 6, 0, 0, 0)) +
            chunk(b"IDAT", zlib.compress(b"".join(rows), 9)) +
            chunk(b"IEND", b""))


# ICNS entry types holding PNG data, with the pixel size of each
ICON_ICNS_TYPES = [(b"icp4", 16), (b"icp5", 32), (b"ic11", 32), (b"ic12", 64),
                   (b"ic07", 128), (b"ic13", 256), (b"ic08", 256),
                   (b"ic14", 512), (b"ic09", 512)]


def icon_make_icns():
    """An .icns file written directly (no iconutil needed)."""
    pngs = {}
    body = b""
    for tag, size in ICON_ICNS_TYPES:
        if size not in pngs:
            pngs[size] = icon_render_png(size)
        body += tag + struct.pack(">I", len(pngs[size]) + 8) + pngs[size]
    return b"icns" + struct.pack(">I", len(body) + 8) + body


def copy_engine(dest):
    """The engine (this package) into dest, beside the game's script."""
    here = os.path.dirname(os.path.abspath(__file__))
    target = os.path.join(dest, "tilerpg")
    if os.path.exists(target):
        shutil.rmtree(target)
    shutil.copytree(here, target,
                    ignore=shutil.ignore_patterns("__pycache__", "*.pyc"))


def icon_build_app(dest):
    """Build a macOS <name>.app bundle (with icon) in dest."""
    app = os.path.join(dest, G.ICON_NAME + ".app")
    if os.path.exists(app):
        shutil.rmtree(app)
    macos = os.path.join(app, "Contents", "MacOS")
    res = os.path.join(app, "Contents", "Resources")
    os.makedirs(macos)
    os.makedirs(res)
    shutil.copy(os.path.abspath(G.__file__),
                os.path.join(res, G.ICON_NAME + ".py"))
    copy_engine(res)
    launcher = os.path.join(macos, G.ICON_NAME)
    with open(launcher, "w") as fh:
        fh.write('#!/bin/sh\nexec "%s" "$(dirname "$0")/../Resources/%s.py" '
                 '"$@"\n' % (sys.executable, G.ICON_NAME))
    os.chmod(launcher, 0o755)
    with open(os.path.join(res, G.ICON_NAME + ".icns"), "wb") as fh:
        fh.write(icon_make_icns())
    info = {
        "CFBundleName": G.ICON_NAME,
        "CFBundleDisplayName": G.ICON_NAME,
        "CFBundleIdentifier": "org.badgerjh." + G.ICON_NAME,
        "CFBundleExecutable": G.ICON_NAME,
        "CFBundleIconFile": G.ICON_NAME,
        "CFBundlePackageType": "APPL",
        "CFBundleShortVersionString": "1.0",
        "NSHighResolutionCapable": True,
    }
    with open(os.path.join(app, "Contents", "Info.plist"), "wb") as fh:
        plistlib.dump(info, fh)
    return app


# Filled in with the game's title, id and colour.
ANDROID_SPEC = """\
[app]
title = %(title)s
package.name = %(id)s
package.domain = org.badgerjh
source.dir = .
source.include_exts = py,png
# (files with no extension get in regardless: keep the build's tar out)
source.exclude_patterns = tar
version = 1.0
# Kivy draws it; pyjnius reaches Android's MediaPlayer for the sound.
# Kivy's recipe brings requests, and requests charset-normalizer, which
# python-for-android would fetch as a compiled Android wheel and then fail
# to install; naming its pure-Python wheel here keeps it out of the way.
requirements = python3,kivy,pyjnius,charset-normalizer@https://files.pythonhosted.org/packages/fc/ad/d07d7862a62ffa6d79d68074d14823243dd235a77c45262acbf6adeb28bf/charset_normalizer-3.5.2-py3-none-any.whl
orientation = portrait, landscape
fullscreen = 0
icon.filename = %%(source.dir)s/icon.png
presplash.filename = %%(source.dir)s/icon.png
android.presplash_color = %(colour)s
# 64-bit ARM only: nearly every phone, and what the Play Store asks for.
# (Building for two at once breaks python-for-android's pip: it makes the
# same venv again for the second, over the first's upgraded pip.)
android.archs = arm64-v8a
android.allow_backup = True
# say yes to Google's SDK licence, which would otherwise be asked for,
# and wait for an answer that a Docker build can't give
android.accept_sdk_license = True

[buildozer]
log_level = 2
# in Docker under Colima the project looks root's, so Buildozer runs as
# root there; don't stop to ask about it (it's harmless in a container)
warn_on_root = 0
"""
ANDROID_TAR = r'''#!/home/user/.venv/bin/python3
"""tar, for the kivy/buildozer image on a Mac.  Its GNU tar unpacks with
the openat2 system call, which neither Rosetta nor QEMU can run, so every
unpacking fails ("Cannot mkdir: Function not implemented").  This unpacks
with Python's tarfile instead, refusing paths that leave the folder as GNU
tar does, and hands anything else to the real tar.  Written by
a game's --build-android, and mounted over the image's tar."""
import os
import sys
import tarfile

REAL = "/usr/bin/tar"


def real():
    os.execv(REAL, [REAL] + sys.argv[1:])


def main(args):
    if not args:
        real()
    first = args[0].lstrip("-")
    if args[0].startswith("--") or not first.isalpha() or "x" not in first:
        real()                      # not unpacking: the real tar can
    archive, dest, strip = None, ".", 0
    rest = args[1:]
    if "f" in first:
        if not rest:
            real()
        archive, rest = rest[0], rest[1:]
    while rest:
        a = rest.pop(0)
        if a == "-C" and rest:
            dest = rest.pop(0)
        elif a.startswith("--strip-components="):
            strip = int(a.split("=", 1)[1])
        elif a.startswith("--") and a in (
                "--no-same-owner", "--no-same-permissions", "--overwrite"):
            pass
        else:
            real()                  # members or options we don't know
    if archive is None or archive == "-":
        real()
    with tarfile.open(archive) as tf:
        members = []
        for m in tf.getmembers():
            if strip:
                parts = m.name.split("/")[strip:]
                if not parts or not parts[0]:
                    continue
                m.name = "/".join(parts)
            members.append(m)
        tf.extractall(dest, members=members, filter="tar")


main(sys.argv[1:])
'''
ANDROID_BUILD = r'''#!/bin/sh
# Build the Android app with Buildozer in Docker (kivy/buildozer), from
# this folder wherever it's run from: ./build.sh, or ./build.sh with
# Buildozer's own arguments (default: -v android debug).  The APK lands in
# bin/.  Written by a game's --build-android.
#
#   buildozer-home      Docker volume: Android's SDK and NDK.
#   buildozer-platform  Docker volume: python-for-android and all it has
#                       compiled (Python, SDL2, Kivy...), at
#                       .buildozer/android/platform.  Both are shared by
#                       every project built with this script, so the second
#                       needn't download or compile them again; build one
#                       at a time, all for the same arch (arm64-v8a).  They
#                       live on Colima's Linux disk, since the NDK has names
#                       a Mac's disk can't tell apart (xt_RATEEST.h and
#                       xt_rateest.h).  The rest of .buildozer stays here.
#   tar                 this folder's tar, over the image's own, which can't
#                       unpack under Intel emulation on a Mac.
#   ~/.android-keys/<package.domain>.<package.name>
#                       the container's ~/.android (at /root too, since
#                       under Colima the build runs as root and Java looks
#                       there): the debug key the APK is signed with, one
#                       folder per app, named by its Android id and shared
#                       by every engine's build.sh.  It's kept out of this
#                       folder so that deleting this can't lose the key: a
#                       phone refuses an update signed with a different key
#                       ("App not installed"), and the app must then be
#                       uninstalled, saved game and all.  Back it up.  A
#                       key an older build.sh left in .android moves there.
#
# It holds nothing of any one app: copy it, with tar, next to another
# project's buildozer.spec to build that the same way.
#
# Before each build the pip venv python-for-android makes is cleared:
# it makes it afresh over the old one, mixing two versions of pip.
set -e
cd "$(dirname "$0")"
[ $# -gt 0 ] || set -- -v android debug
APP="$(sed -n 's/^package\.domain *= *//p' buildozer.spec).$(sed -n 's/^package\.name *= *//p' buildozer.spec)"
KEYS="$HOME/.android-keys/$APP"
mkdir -p "$KEYS"
if [ -f .android/debug.keystore ]; then
    if [ ! -f "$KEYS/debug.keystore" ]; then
        mv .android/debug.keystore "$KEYS/"
    elif cmp -s .android/debug.keystore "$KEYS/debug.keystore"; then
        rm .android/debug.keystore
    else
        echo "build.sh: .android/debug.keystore and $KEYS/debug.keystore" \
             "are different keys; keep the one your installed app was" \
             "signed with and remove the other" >&2
        exit 1
    fi
fi
exec docker run --rm --platform linux/amd64 \
    -v buildozer-home:/home/user/.buildozer \
    -v "$PWD":/home/user/hostcwd \
    -v buildozer-platform:/home/user/hostcwd/.buildozer/android/platform \
    -v "$PWD/tar":/usr/local/bin/tar:ro \
    -v "$KEYS":/home/user/.android \
    -v "$KEYS":/root/.android \
    --entrypoint /bin/bash kivy/buildozer -c \
    'rm -rf /home/user/hostcwd/.buildozer/android/platform/build-*/build/venv
     exec /usr/local/bin/entrypoint.sh "$@"' build "$@"
'''


def build_android(dest):
    """A folder for Buildozer to make an Android app of: the game as
    main.py, its icon, a buildozer.spec (written only if there isn't one,
    so that your changes to it stay), and build.sh and the tar it uses,
    for building in Docker (see ANDROID_BUILD and ANDROID_TAR)."""
    os.makedirs(dest, exist_ok=True)
    for name, text in (("tar", ANDROID_TAR), ("build.sh", ANDROID_BUILD)):
        path = os.path.join(dest, name)
        with open(path, "w") as fh:
            fh.write(text)
        os.chmod(path, 0o755)
    shutil.copy(os.path.abspath(G.__file__), os.path.join(dest, "main.py"))
    copy_engine(dest)
    with open(os.path.join(dest, "icon.png"), "wb") as fh:
        fh.write(icon_render_png(512))
    spec = os.path.join(dest, "buildozer.spec")
    if not os.path.exists(spec):
        with open(spec, "w") as fh:
            fh.write(ANDROID_SPEC % {"title": G.TITLE, "id": G.ICON_NAME,
                                    "colour": G.PANEL})
    return dest


def icon_args(args):
    """Handle --build-app [DIR], --build-android [DIR] and --icon-png SIZE
    [OUT]; True if handled."""
    if args[:1] == ["--build-android"]:
        print(build_android(args[1] if len(args) > 1 else os.path.join(
            os.path.dirname(os.path.abspath(G.__file__)),
            G.ICON_NAME + "-android")))
        return True
    if args[:1] == ["--build-app"]:
        print(icon_build_app(args[1] if len(args) > 1 else
                             os.path.dirname(os.path.abspath(G.__file__))))
        return True
    if args[:1] == ["--icon-png"] and len(args) >= 2:
        out = args[2] if len(args) > 2 else G.ICON_NAME + ".png"
        with open(out, "wb") as fh:
            fh.write(icon_render_png(int(args[1])))
        return True
    return False


def set_window_icon(root):
    try:
        root._icon = tk.PhotoImage(data=G.ICON_PNG)
        root.iconphoto(True, root._icon)
    except tk.TclError:
        pass


def main():
    if icon_args(sys.argv[1:]):
        return
    if "--selftest" in sys.argv:
        G.selftest()
        return
    ui = os.environ.get(G.ICON_NAME.upper() + "_UI")
    if "--kivy" in sys.argv or ui == "kivy" or tk is None:
        shell = G.KivyShell()
        shell.set_icon()
        shell.run(lambda: G.Game(shell))      # (after "Loading..." is up)
        return
    shell = G.TkShell(tk.Tk())
    G.Game(shell)
    shell.set_icon()
    shell.run()
