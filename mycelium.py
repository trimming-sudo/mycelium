#!/usr/bin/env python3
"""mycelium — living fungal network, fruiting bodies & bioluminescent pulses."""

__version__ = "2.6.0"

import argparse
import json
import math
import os
import random
import re
import select
import shutil
import signal
import struct
import sys
import time
import zlib
from pathlib import Path

IS_WINDOWS = sys.platform == "win32"

try:
    import termios
except ImportError:  # pragma: no cover - Windows has no termios
    termios = None

try:
    import msvcrt
except ImportError:  # pragma: no cover - POSIX has no msvcrt
    msvcrt = None

THEMES = {
    "aurora": dict(
        ramp=[(10, 8, 26), (58, 28, 110), (70, 120, 225), (94, 240, 220), (238, 255, 252)],
        pulse=(150, 255, 238),
        mush=((110, 90, 245), (110, 240, 225), (245, 255, 255)),
        spore=(120, 255, 200),
        food=(255, 150, 220),
    ),
    "pandora": dict(
        ramp=[(8, 12, 28), (14, 52, 95), (25, 175, 185), (85, 245, 225), (235, 255, 250)],
        pulse=(120, 255, 245),
        mush=((35, 185, 195), (145, 255, 240), (255, 255, 255)),
        spore=(135, 255, 235),
        food=(255, 145, 225),
    ),
    "cordyceps": dict(
        ramp=[(22, 10, 8), (115, 42, 16), (225, 115, 28), (255, 195, 65), (255, 250, 215)],
        pulse=(255, 225, 120),
        mush=((225, 95, 25), (255, 185, 55), (255, 245, 210)),
        spore=(255, 215, 110),
        food=(255, 75, 95),
    ),
    "amethyst": dict(
        ramp=[(18, 6, 28), (85, 18, 120), (175, 45, 215), (235, 125, 255), (255, 235, 255)],
        pulse=(245, 175, 255),
        mush=((165, 38, 205), (235, 115, 255), (255, 235, 255)),
        spore=(235, 155, 255),
        food=(95, 235, 255),
    ),
    "catppuccin": dict(
        ramp=[(30, 30, 46), (88, 91, 112), (137, 180, 250), (203, 166, 247), (245, 224, 220)],
        pulse=(203, 166, 247),
        mush=((137, 180, 250), (203, 166, 247), (245, 194, 231)),
        spore=(166, 227, 161),
        food=(249, 226, 175),
    ),
    "tokyonight": dict(
        ramp=[(26, 27, 38), (65, 72, 104), (122, 162, 247), (115, 218, 202), (192, 202, 245)],
        pulse=(115, 218, 202),
        mush=((122, 162, 247), (187, 154, 247), (247, 118, 142)),
        spore=(125, 207, 255),
        food=(255, 158, 100),
    ),
    "toxic": dict(
        ramp=[(6, 18, 10), (16, 75, 32), (38, 185, 65), (135, 255, 115), (235, 255, 230)],
        pulse=(175, 255, 125),
        mush=((35, 165, 55), (125, 255, 95), (235, 255, 225)),
        spore=(145, 255, 115),
        food=(255, 215, 65),
    ),
    "crimson": dict(
        ramp=[(20, 6, 8), (95, 16, 24), (195, 32, 42), (255, 95, 95), (255, 230, 230)],
        pulse=(255, 145, 145),
        mush=((185, 25, 35), (255, 85, 85), (255, 225, 225)),
        spore=(255, 125, 125),
        food=(255, 215, 95),
    ),
    "nord": dict(
        ramp=[(46, 52, 64), (76, 86, 106), (136, 192, 208), (143, 188, 187), (236, 239, 244)],
        pulse=(136, 192, 208),
        mush=((94, 129, 172), (136, 192, 208), (236, 239, 244)),
        spore=(163, 190, 140),
        food=(235, 203, 139),
    ),
    "gruvbox": dict(
        ramp=[(40, 40, 40), (80, 73, 69), (215, 153, 33), (250, 189, 47), (251, 241, 199)],
        pulse=(250, 189, 47),
        mush=((204, 36, 29), (250, 189, 47), (251, 241, 199)),
        spore=(184, 187, 38),
        food=(211, 134, 155),
    ),
    "dracula": dict(
        ramp=[(40, 42, 54), (68, 71, 90), (189, 147, 249), (139, 233, 253), (248, 248, 242)],
        pulse=(189, 147, 249),
        mush=((255, 121, 198), (189, 147, 249), (248, 248, 242)),
        spore=(80, 250, 123),
        food=(255, 184, 108),
    ),
    "solarized": dict(
        ramp=[(0, 43, 54), (7, 54, 66), (38, 139, 210), (42, 161, 152), (253, 246, 227)],
        pulse=(42, 161, 152),
        mush=((211, 54, 130), (38, 139, 210), (253, 246, 227)),
        spore=(133, 153, 0),
        food=(181, 137, 0),
    ),
}
THEME_NAMES = list(THEMES.keys())

PRESETS = {
    "calm": {"speed": 0.7, "decay": 0.6, "cluster": 0.5},
    "balanced": {"speed": 1.0, "decay": 1.0, "cluster": 1.0},
    "bloom": {"speed": 1.5, "decay": 0.7, "cluster": 1.3},
    "chaos": {"speed": 2.2, "decay": 2.0, "cluster": 1.8},
}

SETTINGS_ROWS = ("preset", "theme", "cluster", "speed", "decay", "fps")
FRESH = 2.5  # seconds before a hypha cell can be fused into


def scale(c, f):
    return tuple(min(255, max(0, int(v * f))) for v in c)


def mix(a, b, t):
    return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))


def make_lut(stops, n=256):
    segs = len(stops) - 1
    lut = []
    for i in range(n):
        t = (i / (n - 1)) * segs
        j = min(int(t), segs - 1)
        f = t - j
        lut.append(mix(stops[j], stops[j + 1], f))
    return lut


def color_lut(c):
    return make_lut([scale(c, 0.05), scale(c, 0.45), c, mix(c, (255, 255, 255), 0.6)])


def build_rgb_luts(theme):
    """Raw RGB color tables for each layer, shared by the terminal and PNGs."""
    return [
        make_lut(theme["ramp"]),
        color_lut(theme["pulse"]),
        make_lut([scale(theme["mush"][0], 0.08), *theme["mush"]]),
        color_lut(theme["spore"]),
        color_lut(theme["food"]),
    ]


def build_luts(theme):
    luts = build_rgb_luts(theme)
    fg, bg = [], []
    for lut in luts:
        fg.append([f"\x1b[38;2;{r};{g};{b}m" for r, g, b in lut])
        bg.append([f"\x1b[48;2;{r};{g};{b}m" for r, g, b in lut])
    return fg, bg


def write_png(path, width, height, rows):
    """Write an 8-bit RGB PNG using only the standard library.

    ``rows`` is an iterable of byte strings, three bytes per pixel.  The
    renderer feeds it one scanline at a time, so snapshots of large terminals
    do not need a third-party imaging library.
    """
    raw = bytearray()
    for row in rows:
        raw.append(0)  # filter type 0 (None)
        raw.extend(row)
    compressed = zlib.compress(bytes(raw), 6)

    def chunk(tag, data):
        return (
            struct.pack(">I", len(data))
            + tag
            + data
            + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)
        )

    with open(path, "wb") as fh:
        fh.write(b"\x89PNG\r\n\x1a\n")
        fh.write(chunk(b"IHDR", struct.pack(">IIBBBBB", width, height, 8, 2, 0, 0, 0)))
        fh.write(chunk(b"IDAT", compressed))
        fh.write(chunk(b"IEND", b""))


def config_dir():
    """Per-user configuration directory, following platform conventions."""
    if IS_WINDOWS:
        base = os.environ.get("APPDATA")
        root = Path(base) if base else Path.home() / "AppData" / "Roaming"
    else:
        base = os.environ.get("XDG_CONFIG_HOME")
        root = Path(base) if base else Path.home() / ".config"
    return root / "mycelium"


def load_settings():
    """Read saved settings, returning an empty dict when there is nothing usable."""
    try:
        data = json.loads((config_dir() / "config.json").read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {}
    return data if isinstance(data, dict) else {}


def save_settings(data):
    """Persist settings and report whether the write succeeded."""
    path = config_dir() / "config.json"
    try:
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(data, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    except OSError:
        return False
    return True


def clamp_float(value, low, high, fallback):
    """Coerce a user or config value into a numeric range."""
    try:
        number = float(value)
    except (TypeError, ValueError):
        return fallback
    if not math.isfinite(number):
        return fallback
    return max(low, min(high, number))


def farthest_spot(sites, w, h, tries=32, margin=3.0, cluster=1.0):
    """Pick a point for the next colony.

    With ``cluster=1`` this is the classic farthest-point sampling: several
    random candidates are scored by their distance to the nearest colony, so
    new colonies spread across the terminal.  Lower values widen the search
    (looser colonies); higher values bias the choice towards the closest
    candidate, which packs new colonies next to the old ones.
    """
    if not sites:
        return (
            random.uniform(w * 0.15, w * 0.85),
            random.uniform(h * 0.15, h * 0.85),
        )
    cluster = max(0.0, min(2.0, cluster))
    if cluster < 1.0:
        tries = max(1, round(tries * (1.0 + 1.5 * (1.0 - cluster))))
    best = (w * 0.5, h * 0.5)
    best_score = -math.inf
    x_hi, y_hi = max(margin, w - margin), max(margin, h - margin)
    blend = max(0.0, cluster - 1.0)
    for _ in range(tries):
        x = random.uniform(margin, x_hi)
        y = random.uniform(margin, y_hi)
        d = min((x - sx) ** 2 + (y - sy) ** 2 for sx, sy in sites)
        score = d * (1.0 - 2.0 * blend)
        if score > best_score:
            best_score, best = score, (x, y)
    return best


def colony_target(area, cluster=1.0):
    """How many colonies should share a screen of ``area`` cells."""
    cluster = max(0.0, min(2.0, cluster))
    base = max(2, min(6, area // 900))
    if cluster <= 1.0:
        factor = 0.6 + 0.4 * cluster
    else:
        factor = 1.0 + 0.5 * (cluster - 1.0)
    return max(1, min(9, round(base * factor)))


WINDOWS_KEYS = {
    ("\x00", "H"): b"\x1b[A",
    ("\x00", "P"): b"\x1b[B",
    ("\x00", "K"): b"\x1b[D",
    ("\x00", "M"): b"\x1b[C",
    ("\xe0", "H"): b"\x1b[A",
    ("\xe0", "P"): b"\x1b[B",
    ("\xe0", "K"): b"\x1b[D",
    ("\xe0", "M"): b"\x1b[C",
}


def translate_windows_key(prefix, key):
    """Turn a two-byte Windows console key code into an ANSI sequence."""
    return WINDOWS_KEYS.get((prefix, key), b"")


def read_windows_input(timeout):
    """Read whatever keys are available within ``timeout`` seconds.

    ``msvcrt`` has no ``select``, so poll the console and translate the
    two-byte codes Windows uses for arrows into the same escape sequences the
    POSIX path sees.  Mouse reporting is not available through ``msvcrt``.
    """
    if msvcrt is None:  # pragma: no cover - only on exotic Python builds
        time.sleep(max(0.0, timeout))
        return b""
    end = time.monotonic() + max(0.0, timeout)
    data = bytearray()
    while True:
        while msvcrt.kbhit():
            ch = msvcrt.getwch()
            if ch in ("\x00", "\xe0"):
                data += translate_windows_key(ch, msvcrt.getwch())
                continue
            data += ch.encode("utf-8", "replace")
        if data or time.monotonic() >= end:
            return bytes(data)
        time.sleep(0.004)


def enable_windows_console():
    """Enable ANSI escape handling in the Windows console.

    Returns the previous console modes so they can be restored, or ``None`` if
    the process is not attached to a classic console (Windows Terminal still
    understands the escapes, so this is not fatal).
    """
    if not IS_WINDOWS:  # pragma: no cover - exercised by the Windows CI job
        return None
    try:
        import ctypes

        kernel32 = ctypes.windll.kernel32
        kernel32.GetStdHandle.argtypes = [ctypes.c_uint32]
        kernel32.GetStdHandle.restype = ctypes.c_void_p
        kernel32.GetConsoleMode.argtypes = [
            ctypes.c_void_p,
            ctypes.POINTER(ctypes.c_uint32),
        ]
        kernel32.GetConsoleMode.restype = ctypes.c_int
        kernel32.SetConsoleMode.argtypes = [ctypes.c_void_p, ctypes.c_uint32]
        kernel32.SetConsoleMode.restype = ctypes.c_int

        handle = kernel32.GetStdHandle(-11)  # STD_OUTPUT_HANDLE
        mode = ctypes.c_uint32()
        if not handle or not kernel32.GetConsoleMode(handle, ctypes.byref(mode)):
            return None
        old_mode = mode.value
        # ENABLE_PROCESSED_OUTPUT | ENABLE_VIRTUAL_TERMINAL_PROCESSING
        if not kernel32.SetConsoleMode(handle, old_mode | 0x0001 | 0x0004):
            return None
        return (handle, old_mode)
    except Exception:  # pragma: no cover - defensive
        return None


def restore_windows_console(saved):
    """Restore the console mode returned by :func:`enable_windows_console`."""
    if not saved or not IS_WINDOWS:  # pragma: no cover - Windows only
        return
    try:
        import ctypes

        kernel32 = ctypes.windll.kernel32
        kernel32.SetConsoleMode.argtypes = [ctypes.c_void_p, ctypes.c_uint32]
        kernel32.SetConsoleMode(saved[0], saved[1])
    except Exception:  # pragma: no cover - defensive
        pass


class Tip:
    __slots__ = ("x", "y", "angle", "speed", "age", "branch_cd", "food", "pulse_cd", "colony")

    def __init__(self, x, y, angle, colony=0):
        self.x, self.y, self.angle = float(x), float(y), float(angle)
        self.speed = random.uniform(0.75, 1.25)
        self.age = 0
        self.branch_cd = random.randint(15, 35)
        self.food = None
        self.pulse_cd = 0.0
        self.colony = colony


class Pulse:
    __slots__ = ("x", "y", "recent", "rset", "trail", "life", "acc")

    def __init__(self, x, y):
        self.x, self.y = int(x), int(y)
        self.recent, self.rset, self.trail = [], set(), []
        self.life = 70
        self.acc = 0.0


class Mushroom:
    __slots__ = ("x", "y", "height", "max_height", "cap_rad", "grow_t", "spore_timer")

    def __init__(self, x, y):
        self.x, self.y = float(x), float(y)
        self.height = 0.5
        self.max_height = random.uniform(3.5, 6.5)
        self.cap_rad = random.uniform(1.8, 3.2)
        self.grow_t = 0.0
        self.spore_timer = random.uniform(1.0, 2.5)


class Spore:
    __slots__ = ("x", "y", "vx", "vy", "phase", "freq", "age", "life")

    def __init__(self, x, y):
        self.x, self.y = float(x), float(y)
        self.vx, self.vy = random.uniform(-0.45, 0.45), random.uniform(-0.85, -0.25)
        self.phase, self.freq = random.uniform(0, math.tau), random.uniform(1.2, 2.5)
        self.age, self.life = 0.0, random.randint(45, 110)


def main():
    p = argparse.ArgumentParser(
        prog="mycelium", description="Living fungal network for the terminal."
    )
    p.add_argument(
        "-t",
        "--theme",
        default=None,
        metavar="NAME",
        help="color theme, or 'random' (default: aurora)",
    )
    p.add_argument(
        "-s",
        "--speed",
        type=float,
        default=None,
        metavar="X",
        help="growth speed, 0.2-3.0 (default: 1.0)",
    )
    p.add_argument(
        "--fps", type=int, default=None, metavar="N", help="target frame rate, 10-60 (default: 28)"
    )
    p.add_argument(
        "--decay",
        type=float,
        default=None,
        metavar="X",
        help="fade rate, 0.2-3.0 (default: 1.0)",
    )
    p.add_argument(
        "--cluster",
        type=float,
        default=None,
        metavar="X",
        help="colony spacing, 0.0 loose to 2.0 tight (default: 1.0)",
    )
    p.add_argument(
        "--preset",
        choices=list(PRESETS),
        default=None,
        metavar="NAME",
        help="start from a preset: " + ", ".join(PRESETS),
    )
    p.add_argument(
        "--seed", type=int, default=None, metavar="N", help="random seed for a reproducible colony"
    )
    p.add_argument("--no-mouse", action="store_true", help="do not capture the mouse")
    p.add_argument("--no-config", action="store_true", help="ignore saved settings")
    p.add_argument("--menu", action="store_true", help="open the theme picker on start")
    p.add_argument("--settings", action="store_true", help="open the settings panel on start")
    p.add_argument("--list", action="store_true", help="print theme names and exit")
    p.add_argument("-v", "--version", action="version", version=f"%(prog)s {__version__}")
    args = p.parse_args()
    seed = args.seed if args.seed is not None else random.randrange(1_000_000)
    random.seed(seed)
    if args.list:
        print("Themes:", ", ".join(THEME_NAMES))
        print("Presets:", ", ".join(PRESETS))
        return
    config = {} if args.no_config else load_settings()
    theme_name = str(args.theme or config.get("theme") or "aurora").lower()
    if theme_name == "random":
        theme_idx = random.randrange(len(THEME_NAMES))
    elif theme_name in THEMES:
        theme_idx = THEME_NAMES.index(theme_name)
    else:
        print(f"Unknown theme. Available: {', '.join(THEME_NAMES)}", file=sys.stderr)
        sys.exit(1)
    if IS_WINDOWS:
        if msvcrt is None:  # pragma: no cover - only on exotic Python builds
            print("mycelium needs Windows Terminal or a VT-capable console.", file=sys.stderr)
            sys.exit(1)
    elif termios is None:
        print("mycelium needs a POSIX terminal (Linux, macOS or WSL).", file=sys.stderr)
        sys.exit(1)
    if not sys.stdout.isatty():
        print("mycelium must be run in an interactive terminal.", file=sys.stderr)
        sys.exit(1)

    theme = THEMES[THEME_NAMES[theme_idx]]
    fg_luts, bg_luts = build_luts(theme)
    preset = PRESETS.get(args.preset) if args.preset else None
    base_speed = preset["speed"] if preset else config.get("speed", 1.0)
    base_decay = preset["decay"] if preset else config.get("decay", 1.0)
    base_cluster = preset["cluster"] if preset else config.get("cluster", 1.0)
    sim_speed = clamp_float(args.speed if args.speed is not None else base_speed, 0.2, 3.0, 1.0)
    decay_rate = clamp_float(args.decay if args.decay is not None else base_decay, 0.2, 3.0, 1.0)
    cluster = clamp_float(args.cluster if args.cluster is not None else base_cluster, 0.0, 2.0, 1.0)
    target_fps = int(
        clamp_float(args.fps if args.fps is not None else config.get("fps", 28), 10, 60, 28)
    )
    target_dt = 1.0 / target_fps

    running = True

    def stop(*_):
        nonlocal running
        running = False

    for sig in (signal.SIGINT, signal.SIGTERM):
        try:
            signal.signal(sig, stop)
        except (AttributeError, OSError, ValueError):  # pragma: no cover - Windows quirks
            pass

    is_tty = sys.stdin.isatty()
    fd = sys.stdin.fileno() if (is_tty and not IS_WINDOWS) else -1
    old_tty = termios.tcgetattr(fd) if (is_tty and not IS_WINDOWS and termios is not None) else None

    cols, rows = shutil.get_terminal_size((80, 24))
    cols, rows = max(16, cols), max(8, rows)
    w, h = cols, rows * 2

    field, hypha, tints, stamp = [], [], [], []
    prev_screen = []
    tips, nutrients, pulses, mushrooms, spores = [], [], [], [], []
    colony_sites = {}
    next_colony = 0
    lure_nut = None
    lure_until = 0.0
    sim_t, last_t, paused = 0.0, time.monotonic(), False
    toast_msg = ""
    toast_until = 0.0

    def tip_limit():
        return max(12, min(48, (w * h) // 85))

    def target_colonies():
        return colony_target(w * h, cluster)

    def init_colony(cx=None, cy=None):
        nonlocal next_colony
        if cx is None or cy is None:
            cx, cy = farthest_spot(list(colony_sites.values()), w, h, cluster=cluster)
        cx = max(2.0, min(w - 2.0, cx))
        cy = max(2.0, min(h - 2.0, cy))
        cid = next_colony
        next_colony += 1
        colony_sites[cid] = (cx, cy)
        n = random.randint(3, 5)
        for i in range(n):
            tips.append(Tip(cx, cy, (i / n) * math.tau + random.uniform(-0.3, 0.3), cid))

    def seed_colonies():
        while len(colony_sites) < target_colonies():
            init_colony()

    def spawn_nutrient(nx=None, ny=None, val=180.0):
        if nx is None:
            nx = random.uniform(6.0, w - 6.0)
        if ny is None:
            ny = random.uniform(4.0, h - 4.0)
        nx = max(2.0, min(w - 2.0, nx))
        ny = max(2.0, min(h - 2.0, ny))
        if len(nutrients) < 24:
            nut = [float(nx), float(ny), float(val), float(val)]
            nutrients.append(nut)
            return nut
        return None

    def reset_world():
        nonlocal field, hypha, tints, stamp, prev_screen
        field = [0] * (w * h)
        hypha = [0] * (w * h)
        tints = [0] * (w * h)
        stamp = [-1e9] * (w * h)
        prev_screen = [None] * (cols * rows)
        tips.clear()
        nutrients.clear()
        pulses.clear()
        mushrooms.clear()
        spores.clear()
        colony_sites.clear()
        seed_colonies()
        for _ in range(max(4, min(10, (w * h) // 400))):
            spawn_nutrient()

    reset_world()

    def show_toast(msg, seconds=1.6):
        nonlocal toast_msg, toast_until
        toast_msg = msg
        toast_until = time.monotonic() + seconds

    def set_cluster(value, quiet=False):
        nonlocal cluster
        cluster = round(max(0.0, min(2.0, value)), 1)
        while len(colony_sites) > target_colonies():
            cid = max(colony_sites)
            del colony_sites[cid]
            tips[:] = [tip for tip in tips if tip.colony != cid]
        if len(colony_sites) < target_colonies() and len(tips) < tip_limit():
            init_colony()
        if not quiet:
            label = "loose" if cluster < 0.9 else ("tight" if cluster > 1.1 else "balanced")
            show_toast(f"cluster {cluster:.1f} · {label}")

    def set_speed(value, quiet=False):
        nonlocal sim_speed
        sim_speed = round(max(0.2, min(3.0, value)), 2)
        if not quiet:
            show_toast(f"speed {sim_speed:.2f}×")

    def set_decay(value, quiet=False):
        nonlocal decay_rate
        decay_rate = round(max(0.2, min(3.0, value)), 2)
        if not quiet:
            show_toast(f"decay {decay_rate:.2f}×")

    def set_fps(value, quiet=False):
        nonlocal target_fps, target_dt
        target_fps = int(max(10, min(60, value)))
        target_dt = 1.0 / target_fps
        if not quiet:
            show_toast(f"target {target_fps} fps")

    def current_preset():
        for name, data in PRESETS.items():
            if (
                abs(sim_speed - data["speed"]) < 0.005
                and abs(decay_rate - data["decay"]) < 0.005
                and abs(cluster - data["cluster"]) < 0.005
            ):
                return name
        return "custom"

    def apply_preset(name):
        data = PRESETS[name]
        set_speed(data["speed"], quiet=True)
        set_decay(data["decay"], quiet=True)
        set_cluster(data["cluster"], quiet=True)
        show_toast(f"preset {name}")

    def splat(cx, cy, val, rad=1.2, tint=0, grow=False):
        x0, x1 = max(0, int(cx - rad)), min(w, int(cx + rad) + 1)
        y0, y1 = max(0, int(cy - rad)), min(h, int(cy + rad) + 1)
        r2 = rad * rad
        for y in range(y0, y1):
            dy = y - cy
            row = y * w
            for x in range(x0, x1):
                dx = x - cx
                d2 = dx * dx + dy * dy
                if d2 > r2:
                    continue
                v = int(val * max(0.0, 1.0 - math.sqrt(d2) / (rad + 0.01)))
                if v <= 0:
                    continue
                idx = row + x
                if v > field[idx]:
                    field[idx] = min(255, v)
                    tints[idx] = tint
                if grow and v > hypha[idx]:
                    hypha[idx] = min(255, v)
                    stamp[idx] = sim_t

    def grow_line(x0, y0, x1, y1, val=255):
        dist = max(1, int(math.hypot(x1 - x0, y1 - y0) * 1.5))
        for s in range(dist + 1):
            t = s / dist
            splat(x0 + (x1 - x0) * t, y0 + (y1 - y0) * t, val, rad=1.1, grow=True)

    def fire_pulse(x, y):
        if len(pulses) < 40:
            pulses.append(Pulse(x, y))

    def drop_food(x, y, val=240.0):
        nonlocal lure_nut, lure_until
        nut = spawn_nutrient(x, y, val=val)
        if nut is None:
            # Make room for the new meal, but never remove the current lure.
            for i, n in enumerate(nutrients):
                if n is not lure_nut:
                    del nutrients[i]
                    break
            nut = spawn_nutrient(x, y, val=val)
        if nut is None:
            return
        # Release everyone and rally the whole network on the new food.
        for tip in tips:
            tip.food = None
        lure_nut, lure_until = nut, sim_t + 9.0
        for _ in range(10):
            splat(
                x + random.uniform(-2, 2),
                y + random.uniform(-2, 2),
                220,
                rad=2.5,
                tint=4,
            )

    mouse_re = re.compile(rb"\x1b\[<(\d+);(\d+);(\d+)([Mm])")
    ansi_re = re.compile(rb"\x1b\[[0-9;?]*[A-Za-z~]")

    menu = None
    menu_idx = theme_idx
    menu_theme = theme_idx
    settings_idx = 0
    settings_backup = None

    def set_theme(idx):
        nonlocal theme_idx, theme, fg_luts, bg_luts, prev_screen
        theme_idx = idx % len(THEME_NAMES)
        theme = THEMES[THEME_NAMES[theme_idx]]
        fg_luts, bg_luts = build_luts(theme)
        prev_screen = [None] * (cols * rows)

    def snapshot_settings():
        return (theme_idx, cluster, sim_speed, decay_rate, target_fps)

    def restore_settings(snap):
        set_theme(snap[0])
        set_cluster(snap[1], quiet=True)
        set_speed(snap[2], quiet=True)
        set_decay(snap[3], quiet=True)
        set_fps(snap[4], quiet=True)

    def persist_settings():
        data = {
            "theme": THEME_NAMES[theme_idx],
            "cluster": round(cluster, 1),
            "speed": round(sim_speed, 2),
            "decay": round(decay_rate, 2),
            "fps": target_fps,
            "preset": current_preset(),
        }
        show_toast("settings saved" if save_settings(data) else "could not save settings")

    def save_snapshot():
        """Write the current network to a PNG next to the working directory."""
        rgb_luts = build_rgb_luts(theme)
        scale = 4
        stem = time.strftime("mycelium-%Y%m%d-%H%M%S")
        path = os.path.join(os.getcwd(), stem + ".png")
        suffix = 2
        while os.path.exists(path):
            path = os.path.join(os.getcwd(), f"{stem}-{suffix}.png")
            suffix += 1

        def rows():
            for y in range(h):
                row = bytearray()
                offset = y * w
                for x in range(w):
                    value = field[offset + x]
                    if value <= 8:
                        r = g = b = 0
                    else:
                        r, g, b = rgb_luts[tints[offset + x]][value]
                    row.extend((r, g, b) * scale)
                for _ in range(scale):
                    yield bytes(row)

        try:
            write_png(path, w * scale, h * scale, rows())
        except OSError:
            show_toast("snapshot failed")
            return
        show_toast(f"saved {os.path.basename(path)}", seconds=2.4)

    def open_menu(kind):
        nonlocal menu, menu_idx, menu_theme, settings_idx, settings_backup
        menu = kind
        menu_idx = theme_idx
        menu_theme = theme_idx
        if kind == "settings":
            settings_idx = 0
            settings_backup = snapshot_settings()

    def close_menu(apply):
        nonlocal menu, settings_backup
        if menu is None:
            return
        if menu == "themes":
            if apply:
                set_theme(menu_idx)
            else:
                set_theme(menu_theme)
        elif menu == "settings":
            if apply:
                persist_settings()
            elif settings_backup is not None:
                restore_settings(settings_backup)
            settings_backup = None
        menu = None

    def menu_move(delta):
        nonlocal menu_idx
        if menu != "themes":
            return
        menu_idx = (menu_idx + delta) % len(THEME_NAMES)
        set_theme(menu_idx)

    def settings_move(delta):
        nonlocal settings_idx
        settings_idx = (settings_idx + delta) % len(SETTINGS_ROWS)

    def settings_value(row):
        if row == "preset":
            return current_preset()
        if row == "theme":
            return THEME_NAMES[theme_idx]
        if row == "cluster":
            label = "loose" if cluster < 0.9 else ("tight" if cluster > 1.1 else "balanced")
            return f"{cluster:.1f}  {label}"
        if row == "speed":
            return f"{sim_speed:.2f}×"
        if row == "decay":
            return f"{decay_rate:.2f}×"
        if row == "fps":
            return str(target_fps)
        return ""

    def settings_adjust(row, delta):
        if row == "preset":
            names = list(PRESETS)
            current = current_preset()
            index = names.index(current) if current in names else 0
            apply_preset(names[(index + delta) % len(names)])
        elif row == "theme":
            set_theme(theme_idx + delta)
        elif row == "cluster":
            set_cluster(cluster + delta * 0.1, quiet=True)
        elif row == "speed":
            set_speed(sim_speed + delta * 0.1, quiet=True)
        elif row == "decay":
            set_decay(decay_rate + delta * 0.1, quiet=True)
        elif row == "fps":
            set_fps(target_fps + delta * 2, quiet=True)

    def draw_overlay(out):
        if menu is None:
            return

        menu_bg = (13, 16, 24)
        sel_bg = (24, 60, 68)
        border = (92, 214, 202)
        title_c = (236, 250, 255)
        text_c = (158, 170, 186)
        sel_c = (255, 255, 255)
        hint_c = (106, 118, 134)

        def sgr(color, layer):
            return f"\x1b[{layer};2;{color[0]};{color[1]};{color[2]}m"

        def bright(color, factor=1.18):
            return tuple(min(255, int(v * factor)) for v in color)

        inner = max(12, min(50, cols - 4))
        width = inner + 2
        left = max(1, (cols - width) // 2 + 1)

        if menu == "themes":
            entries = [(name, THEMES[name]) for name in THEME_NAMES]
            title = " Themes "
            hint = " ↑↓ choose   enter apply   esc cancel "
        elif menu == "settings":
            entries = [(row, settings_value(row)) for row in SETTINGS_ROWS]
            title = " Settings "
            hint = " ↑↓ row  ←→ change  enter save  esc cancel "
        else:
            entries = [
                ("t / Tab", "theme picker"),
                ("S", "settings panel"),
                ("?", "this help"),
                ("f", "food: rally the whole web"),
                ("m", "sprout a mushroom"),
                ("s", "save a PNG snapshot"),
                ("c / Space", "next theme"),
                ("← / →", "previous / next theme"),
                ("[ / ]", "looser / tighter colonies"),
                ("n / r", "new world"),
                ("+ / -", "speed up / slow down"),
                ("p", "pause"),
            ]
            if IS_WINDOWS:
                entries.append(("mouse", "keyboard only; WSL for mouse"))
            else:
                entries.append(("mouse", "left: food, right: colony"))
                entries.append(("wheel", "change theme"))
            entries.append(("q / Esc", "quit"))
            title = " Controls "
            hint = " ? or esc to close "

        show = max(2, min(len(entries), rows - 7))
        if menu == "themes":
            start = max(0, min(menu_idx - show // 2, len(entries) - show))
            shown = list(enumerate(entries))[start : start + show]
        else:
            shown = list(enumerate(entries))[:show]

        height = show + 6
        top = max(1, (rows - height) // 2 + 1)

        def box_row(r, parts, bg, border_fg=border):
            text = sgr(bg, 48) + sgr(border_fg, 38) + "│"
            used = 0
            for chunk, fg in parts:
                room = inner - used
                if room <= 0:
                    break
                chunk = chunk[:room]
                used += len(chunk)
                text += sgr(fg or text_c, 38) + chunk
            if used < inner:
                text += sgr(text_c, 38) + " " * (inner - used)
            text += sgr(border_fg, 38) + "│\x1b[0m"
            out.append(f"\x1b[{r};{left}H{text}")

        out.append(
            f"\x1b[{top};{left}H{sgr(menu_bg, 48)}{sgr(border, 38)}"
            + "┌"
            + "─" * inner
            + "┐\x1b[0m"
        )

        pad = max(0, (inner - len(title)) // 2)
        title_parts = [
            (" " * pad, None),
            (title, title_c),
        ]
        box_row(top + 1, title_parts, menu_bg)
        box_row(top + 2, [("", None)], menu_bg)

        for row, (idx, entry) in enumerate(shown):
            r = top + 3 + row
            if menu == "themes":
                name, theme_data = entry
                selected = idx == menu_idx
                marker = "▶ " if selected else "  "
                name_c = sel_c if selected else text_c
                dots = [
                    bright(theme_data["ramp"][2]),
                    bright(theme_data["ramp"][3]),
                    bright(theme_data["pulse"]),
                    bright(theme_data["food"]),
                ]
                parts = [
                    (marker, border if selected else hint_c),
                    (name.ljust(12), name_c),
                    ("  ", None),
                ]
                for j, dot in enumerate(dots):
                    if j:
                        parts.append((" ", None))
                    parts.append(("●", dot))
                box_row(r, parts, sel_bg if selected else menu_bg)
            elif menu == "settings":
                row_name, value = entry
                selected = idx == settings_idx
                marker = "▶ " if selected else "  "
                label = row_name.ljust(10)
                gap = max(1, inner - 2 - len(label) - len(value))
                parts = [
                    (marker, border if selected else hint_c),
                    (label, border if selected else text_c),
                    (" " * gap, None),
                    (value, sel_c if selected else text_c),
                ]
                box_row(r, parts, sel_bg if selected else menu_bg)
            else:
                key, desc = entry
                parts = [
                    ("  ", None),
                    (key.ljust(11), border),
                    (desc, text_c),
                ]
                box_row(r, parts, menu_bg)

        box_row(top + 3 + show, [("", None)], menu_bg)
        hint_pad = max(0, (inner - len(hint)) // 2)
        box_row(
            top + 4 + show,
            [(" " * hint_pad, None), (hint, hint_c)],
            menu_bg,
        )
        out.append(
            f"\x1b[{top + height - 1};{left}H{sgr(menu_bg, 48)}{sgr(border, 38)}"
            + "└"
            + "─" * inner
            + "┘\x1b[0m"
        )

    if args.settings:
        open_menu("settings")
    elif args.menu:
        open_menu("themes")

    pending = b""
    esc_at = 0.0
    old_console = None

    try:
        if is_tty:
            if IS_WINDOWS:
                old_console = enable_windows_console()
            elif termios is not None:
                raw = termios.tcgetattr(fd)
                raw[3] &= ~(termios.ECHO | termios.ICANON | termios.IEXTEN | termios.ISIG)
                raw[0] &= ~(termios.IXON | termios.ICRNL)
                raw[6][termios.VMIN] = 0
                raw[6][termios.VTIME] = 0
                termios.tcsetattr(fd, termios.TCSADRAIN, raw)
        mouse_seq = "" if (args.no_mouse or IS_WINDOWS) else "\x1b[?1000h\x1b[?1006h"
        sys.stdout.write(f"\x1b[?1049h\x1b[?25l{mouse_seq}\x1b[2J")
        sys.stdout.flush()
        next_frame = time.monotonic()

        while running:
            now = time.monotonic()
            dt = min(0.08, now - last_t)
            last_t = now

            nc, nr = shutil.get_terminal_size((80, 24))
            nc, nr = max(16, nc), max(8, nr)
            if nc != cols or nr != rows:
                old_w, old_h = w, h
                cols, rows = nc, nr
                w, h = cols, rows * 2
                sx, sy = w / old_w, h / old_h
                for tip in tips:
                    tip.x *= sx
                    tip.y *= sy
                for nut in nutrients:
                    nut[0] *= sx
                    nut[1] *= sy
                for m in mushrooms:
                    m.x *= sx
                    m.y *= sy
                for sp in spores:
                    sp.x *= sx
                    sp.y *= sy
                for cid, (site_x, site_y) in list(colony_sites.items()):
                    colony_sites[cid] = (site_x * sx, site_y * sy)
                pulses.clear()
                if not tips:
                    reset_world()
                else:
                    field = [0] * (w * h)
                    hypha = [0] * (w * h)
                    tints = [0] * (w * h)
                    stamp = [-1e9] * (w * h)
                    prev_screen = [None] * (cols * rows)
                sys.stdout.write("\x1b[2J")
                sys.stdout.flush()

            step = dt * sim_speed

            if not paused:
                sim_t += step

                d = int(1.2 * decay_rate)
                if d < 1:
                    d = 1 if random.random() < decay_rate else 0
                if d:
                    for i in range(w * h):
                        v = field[i]
                        if v:
                            field[i] = v - d if v > d else 0
                        v = hypha[i]
                        if v:
                            hypha[i] = v - d if v > d else 0

                if lure_nut is not None and (
                    sim_t >= lure_until or not any(n is lure_nut for n in nutrients)
                ):
                    lure_nut = None
                rallying = lure_nut is not None

                next_tips = []
                for tip in tips:
                    # --- feeding mode: sit on the nutrient and drain it
                    if tip.food is not None:
                        nut = tip.food
                        if not any(n is nut for n in nutrients):
                            tip.food = None
                        else:
                            nut[2] -= 95.0 * step
                            tip.pulse_cd -= step
                            if tip.pulse_cd <= 0:
                                fire_pulse(tip.x, tip.y)
                                splat(tip.x, tip.y, 255, rad=2.0)
                                tip.pulse_cd = 0.18
                            splat(tip.x, tip.y, 235, rad=1.2)
                            if nut[2] <= 0:
                                for i, n in enumerate(nutrients):
                                    if n is nut:
                                        del nutrients[i]
                                        break
                                if nut is lure_nut:
                                    lure_nut = None
                                spawn_nutrient()
                                if len(mushrooms) < max(4, w // 22):
                                    mushrooms.append(Mushroom(nut[0], nut[1]))
                                tip.food = None
                                tip.branch_cd = 4
                            next_tips.append(tip)
                            continue

                    ox, oy = tip.x, tip.y
                    rally = rallying and lure_nut is not None
                    if rally:
                        # A fresh meal: every tip abandons what it was doing
                        # and sprints towards it, however far away it is.
                        target_nut = lure_nut
                        best_d2 = (lure_nut[0] - ox) ** 2 + (lure_nut[1] - oy) ** 2
                        target_angle = math.atan2(lure_nut[1] - oy, lure_nut[0] - ox)
                    else:
                        best_d2 = (w * 0.55) ** 2
                        target_angle = None
                        target_nut = None
                        for nut in nutrients:
                            d2 = (nut[0] - ox) ** 2 + (nut[1] - oy) ** 2
                            if d2 < best_d2:
                                best_d2 = d2
                                target_angle = math.atan2(nut[1] - oy, nut[0] - ox)
                                target_nut = nut

                    # latch onto food when close enough
                    if target_nut is not None and best_d2 < (25.0 if rally else 9.0):
                        tip.food = target_nut
                        next_tips.append(tip)
                        continue

                    if target_angle is not None:
                        da = (target_angle - tip.angle + math.pi) % math.tau - math.pi
                        tip.angle += da * min(1.0, (6.0 if rally else 3.4) * step)
                    else:
                        tip.angle += math.sin(sim_t * 1.5 + tip.age * 0.12) * 0.08
                        tip.angle += random.uniform(-0.25, 0.25)

                    margin = 3.0
                    if ox < margin:
                        tip.angle += (0.0 - tip.angle) * 0.3
                    elif ox > w - margin:
                        tip.angle += (math.pi - tip.angle) * 0.3
                    if oy < margin:
                        tip.angle += (math.pi * 0.5 - tip.angle) * 0.3
                    elif oy > h - margin:
                        tip.angle += (-math.pi * 0.5 - tip.angle) * 0.3

                    if rally:
                        spd = tip.speed * 2.3
                    else:
                        spd = tip.speed * (1.2 if target_angle is not None else 0.95)
                    nx = ox + math.cos(tip.angle) * spd * (step * 28.0)
                    ny = oy + math.sin(tip.angle) * spd * (step * 28.0)
                    if not (1.0 <= nx < w - 1.0 and 1.0 <= ny < h - 1.0):
                        continue

                    # anastomosis: only onto hyphae older than FRESH seconds.
                    # Skipped while rallying so the rush is not cut short.
                    idx = int(ny) * w + int(nx)
                    if (
                        not rally
                        and tip.age > 18
                        and hypha[idx] > 95
                        and sim_t - stamp[idx] > FRESH
                    ):
                        grow_line(ox, oy, nx, ny)
                        fire_pulse(nx, ny)
                        if len(mushrooms) < max(3, w // 26) and random.random() < 0.28:
                            mushrooms.append(Mushroom(nx, ny))
                        continue

                    grow_line(ox, oy, nx, ny)
                    tip.x, tip.y = nx, ny
                    tip.age += 1
                    tip.branch_cd -= 1

                    can_branch = (len(tips) + len(next_tips)) < tip_limit()
                    if can_branch and tip.branch_cd <= 0:
                        prob = 0.08 if target_angle is not None else 0.035
                        if random.random() < prob * sim_speed:
                            side = random.choice((-1.0, 1.0))
                            next_tips.append(
                                Tip(
                                    nx,
                                    ny,
                                    tip.angle + side * random.uniform(0.55, 1.05),
                                    tip.colony,
                                )
                            )
                            tip.branch_cd = random.randint(22, 50)

                    if tip.age > 380 and random.random() < 0.04:
                        continue
                    next_tips.append(tip)

                tips = next_tips
                alive_colonies = {tip.colony for tip in tips}
                for cid in [c for c in colony_sites if c not in alive_colonies]:
                    del colony_sites[cid]
                if not tips:
                    seed_colonies()
                elif len(colony_sites) < target_colonies() and len(tips) < tip_limit() // 2:
                    init_colony()

                # --- pulses walk the hypha network
                next_pulses = []
                for pl in pulses:
                    pl.acc = min(12.0, pl.acc + 2.0 * step * 28.0)
                    moves = int(pl.acc)
                    pl.acc -= moves
                    for _ in range(moves):
                        best, bestv, bx, by = -1, 45, 0, 0
                        for dy in (-1, 0, 1):
                            for dx in (-1, 0, 1):
                                if dx == 0 and dy == 0:
                                    continue
                                nx2, ny2 = pl.x + dx, pl.y + dy
                                if not (0 <= nx2 < w and 0 <= ny2 < h):
                                    continue
                                ii = ny2 * w + nx2
                                if ii in pl.rset:
                                    continue
                                v = hypha[ii]
                                if v > bestv:
                                    bestv, best, bx, by = v, ii, nx2, ny2
                        if best < 0:
                            pl.life = 0
                            break
                        pl.x, pl.y = bx, by
                        pl.recent.append(best)
                        pl.rset.add(best)
                        if len(pl.recent) > 24:
                            pl.rset.discard(pl.recent.pop(0))
                        pl.trail.append((bx, by))
                        if len(pl.trail) > 10:
                            pl.trail.pop(0)
                    pl.life -= step * 28.0
                    n_tr = len(pl.trail)
                    for i, (tx, ty) in enumerate(pl.trail):
                        splat(tx, ty, 90 + int(165 * (i + 1) / n_tr), rad=1.4, tint=1)
                    if pl.life > 0:
                        next_pulses.append(pl)
                pulses = next_pulses

                # --- mushrooms
                next_mushrooms = []
                for m in mushrooms:
                    if m.height < m.max_height:
                        m.height += 2.2 * step
                    else:
                        m.spore_timer -= step
                        if m.spore_timer <= 0:
                            for _ in range(random.randint(2, 4)):
                                if len(spores) < 160:
                                    spores.append(
                                        Spore(m.x + random.uniform(-0.8, 0.8), m.y - m.height)
                                    )
                            m.spore_timer = random.uniform(0.8, 2.2)
                    for s in range(int(m.height * 2.0)):
                        splat(m.x, m.y - s * 0.5, 245, rad=1.1, tint=2)
                    cap_y = m.y - m.height
                    crad = m.cap_rad * min(1.0, m.height / 3.0)
                    for cx in range(int(-crad * 2), int(crad * 2) + 1):
                        splat(
                            m.x + cx * 0.5,
                            cap_y - math.sin(abs(cx) / (crad * 2.1 + 0.1)) * 0.8,
                            255,
                            rad=1.3,
                            tint=2,
                        )
                    m.grow_t += step
                    if m.grow_t < 45.0:
                        next_mushrooms.append(m)
                mushrooms = next_mushrooms

                # --- spores
                next_spores = []
                for sp in spores:
                    sp.age += step * 28.0
                    sp.x += (sp.vx + math.sin(sim_t * sp.freq + sp.phase) * 0.4) * (step * 24.0)
                    sp.y += sp.vy * (step * 24.0)
                    if sp.age < sp.life and (0 <= sp.x < w and 0 <= sp.y < h):
                        fade = 1.0 - sp.age / sp.life
                        splat(sp.x, sp.y, int(235 * fade), rad=0.9, tint=3)
                        next_spores.append(sp)
                spores = next_spores

                for nut in nutrients:
                    pf = 0.75 + 0.25 * math.sin(sim_t * 3.5 + nut[0])
                    splat(nut[0], nut[1], int(170 * pf), rad=1.4, tint=4)

            # ---------- render ----------
            out = ["\x1b[0m"]
            append = out.append
            last_idx, last_fg, last_bg = -2, None, "default"
            for r_idx in range(rows):
                top_off = (r_idx * 2) * w
                bot_off = (r_idx * 2 + 1) * w
                scr_off = r_idx * cols
                for x in range(cols):
                    it, ib = top_off + x, bot_off + x
                    vt, vb = field[it], field[ib]
                    cidx = scr_off + x
                    pair = (vt, tints[it], vb, tints[ib])
                    if prev_screen[cidx] == pair:
                        continue
                    prev_screen[cidx] = pair
                    if cidx != last_idx + 1 or x == 0:
                        append(f"\x1b[{r_idx + 1};{x + 1}H")
                    if vt <= 8 and vb <= 8:
                        if last_bg != "default":
                            append("\x1b[49m")
                            last_bg = "default"
                        append(" ")
                    elif vt <= 8:
                        if last_bg != "default":
                            append("\x1b[49m")
                            last_bg = "default"
                        fg = fg_luts[tints[ib]][vb]
                        if last_fg != fg:
                            append(fg)
                            last_fg = fg
                        append("▄")
                    elif vb <= 8:
                        if last_bg != "default":
                            append("\x1b[49m")
                            last_bg = "default"
                        fg = fg_luts[tints[it]][vt]
                        if last_fg != fg:
                            append(fg)
                            last_fg = fg
                        append("▀")
                    elif vt == vb and tints[it] == tints[ib]:
                        bg = bg_luts[tints[it]][vt]
                        if last_bg != bg:
                            append(bg)
                            last_bg = bg
                        append(" ")
                    else:
                        fg = fg_luts[tints[it]][vt]
                        bg = bg_luts[tints[ib]][vb]
                        if last_fg != fg:
                            append(fg)
                            last_fg = fg
                        if last_bg != bg:
                            append(bg)
                            last_bg = bg
                        append("▀")
                    last_idx = cidx
            if len(out) > 1 or menu is not None or toast_msg:
                draw_overlay(out)
                if toast_msg:
                    text = f" {toast_msg} "
                    if time.monotonic() < toast_until:
                        out.append(
                            "\x1b[1;1H\x1b[48;2;14;22;28m\x1b[38;2;150;240;225m" + text + "\x1b[0m"
                        )
                    else:
                        out.append("\x1b[1;1H" + " " * len(text) + "\x1b[0m")
                        for x in range(min(cols, len(text))):
                            prev_screen[x] = None
                        toast_msg = ""
                append("\x1b[0m")
                try:
                    sys.stdout.buffer.write(
                        b"\x1b[?2026h" + "".join(out).encode("utf-8") + b"\x1b[?2026l"
                    )
                    sys.stdout.buffer.flush()
                except (BrokenPipeError, OSError):
                    running = False
                    break

            next_frame += target_dt
            if next_frame < time.monotonic():
                next_frame = time.monotonic() + target_dt
            while running:
                rem = next_frame - time.monotonic()
                if rem <= 0.0:
                    break
                if not is_tty:
                    time.sleep(rem)
                    break
                if IS_WINDOWS:
                    try:
                        data = read_windows_input(rem)
                    except KeyboardInterrupt:  # pragma: no cover - Windows only
                        running = False
                        break
                    if not data:
                        break
                else:
                    rlist, _, _ = select.select([fd], [], [], rem)
                    if not rlist:
                        break
                    data = os.read(fd, 4096)
                    if not data:
                        running = False
                        break
                data = pending + data
                pending = b""

                for btn_b, xb, yb, act_b in mouse_re.findall(data):
                    if act_b != b"M":
                        continue
                    btn = int(btn_b)
                    mx = max(0, min(w - 1, int(xb) - 1))
                    my = max(0, min(h - 1, (int(yb) - 1) * 2))
                    if menu == "themes" and btn in (64, 65):
                        menu_move(-1 if btn == 64 else 1)
                    elif menu == "settings" and btn in (64, 65):
                        settings_adjust(SETTINGS_ROWS[settings_idx], -1 if btn == 64 else 1)
                    elif menu is not None:
                        continue
                    elif btn == 0:
                        drop_food(mx, my)
                    elif btn == 2:
                        init_colony(mx, my)
                    elif btn == 64:
                        set_theme(theme_idx - 1)
                    elif btn == 65:
                        set_theme(theme_idx + 1)

                for _params, final in re.findall(rb"\x1b\[([0-9;<=>?]*)([A-Za-z~])", data):
                    if menu == "themes":
                        if final == b"A":
                            menu_move(-1)
                        elif final == b"B":
                            menu_move(1)
                        elif final == b"C":
                            menu_move(1)
                        elif final == b"D":
                            menu_move(-1)
                    elif menu == "settings":
                        if final == b"A":
                            settings_move(-1)
                        elif final == b"B":
                            settings_move(1)
                        elif final == b"C":
                            settings_adjust(SETTINGS_ROWS[settings_idx], 1)
                        elif final == b"D":
                            settings_adjust(SETTINGS_ROWS[settings_idx], -1)
                    elif menu is None:
                        if final == b"C":
                            set_theme(theme_idx + 1)
                        elif final == b"D":
                            set_theme(theme_idx - 1)

                # Keep a trailing, possibly incomplete escape sequence for the
                # next read so split arrows and mouse events are not lost.
                tail = re.search(rb"\x1b(\[[0-9;<=>?]*|[O])?$", data)
                if tail:
                    pending = data[tail.start() :]
                    data = data[: tail.start()]
                    if len(pending) > 64:
                        pending = b""

                cleaned = ansi_re.sub(b"", mouse_re.sub(b"", data))
                for ch in cleaned:
                    if menu == "themes":
                        if ch == 3:
                            running = False
                            break
                        if ch in (27, ord("q"), ord("Q")):
                            close_menu(False)
                        elif ch in (9, ord("t"), ord("T"), 13, 10, 32):
                            close_menu(True)
                        elif ch in (ord("k"), ord("K")):
                            menu_move(-1)
                        elif ch in (ord("j"), ord("J")):
                            menu_move(1)
                        continue
                    if menu == "settings":
                        if ch == 3:
                            running = False
                            break
                        if ch in (27, ord("q"), ord("Q")):
                            close_menu(False)
                        elif ch in (13, 10):
                            close_menu(True)
                        elif ch in (ord("k"), ord("K")):
                            settings_move(-1)
                        elif ch in (ord("j"), ord("J")):
                            settings_move(1)
                        elif ch in (ord("h"), ord("H"), ord("-"), ord("_")):
                            settings_adjust(SETTINGS_ROWS[settings_idx], -1)
                        elif ch in (ord("l"), ord("L"), ord("+"), ord("=")):
                            settings_adjust(SETTINGS_ROWS[settings_idx], 1)
                        elif ch in (ord("r"), ord("R")):
                            apply_preset("balanced")
                        continue
                    if menu == "help":
                        if ch == 3:
                            running = False
                            break
                        if ch in (
                            27,
                            13,
                            10,
                            32,
                            ord("q"),
                            ord("Q"),
                            ord("?"),
                            ord("h"),
                            ord("H"),
                        ):
                            close_menu(False)
                        continue
                    if ch in (ord("q"), ord("Q"), 3):
                        running = False
                        break
                    elif ch == ord("S"):
                        open_menu("settings")
                    elif ch == ord("s"):
                        save_snapshot()
                    elif ch in (ord("t"), ord("T"), 9):
                        open_menu("themes")
                    elif ch in (ord("?"), ord("h"), ord("H")):
                        open_menu("help")
                    elif ch in (ord("c"), ord("C"), ord(" ")):
                        set_theme(theme_idx + 1)
                    elif ch in (ord("["), ord("{")):
                        set_cluster(cluster - 0.1)
                    elif ch in (ord("]"), ord("}")):
                        set_cluster(cluster + 0.1)
                    elif ch in (13, 10):
                        pass
                    elif ch in (ord("f"), ord("F")):
                        drop_food(
                            random.uniform(w * 0.2, w * 0.8),
                            random.uniform(h * 0.2, h * 0.8),
                            val=220.0,
                        )
                    elif ch in (ord("m"), ord("M")):
                        if len(mushrooms) < 64:
                            mushrooms.append(
                                Mushroom(
                                    random.uniform(w * 0.15, w * 0.85),
                                    random.uniform(h * 0.35, h * 0.85),
                                )
                            )
                    elif ch in (ord("n"), ord("N"), ord("r"), ord("R")):
                        reset_world()
                    elif ch in (ord("p"), ord("P")):
                        paused = not paused
                    elif ch in (ord("+"), ord("=")):
                        set_speed(sim_speed + 0.25)
                    elif ch in (ord("-"), ord("_")):
                        set_speed(sim_speed - 0.25)
                if not running:
                    break

            if pending == b"\x1b":
                if not esc_at:
                    esc_at = time.monotonic()
                elif time.monotonic() - esc_at > 0.05:
                    if menu is not None:
                        close_menu(False)
                    else:
                        running = False
                    pending = b""
                    esc_at = 0.0
            else:
                esc_at = 0.0
    finally:
        try:
            sys.stdout.write("\x1b[?1000l\x1b[?1003l\x1b[?1006l\x1b[?25h\x1b[0m\x1b[?1049l")
            sys.stdout.flush()
        except OSError:
            # The terminal or pipe is gone. Close the broken stream so the
            # interpreter does not retry flushing it during shutdown.
            try:
                sys.stdout.close()
            except OSError:
                pass
            try:
                sys.stdout = open(os.devnull, "w")
            except OSError:
                pass
        if IS_WINDOWS:
            restore_windows_console(old_console)
        elif is_tty and old_tty is not None and termios is not None:
            try:
                termios.tcsetattr(fd, termios.TCSADRAIN, old_tty)
            except Exception:
                pass


if __name__ == "__main__":
    main()
