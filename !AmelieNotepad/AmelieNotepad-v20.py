import os
import sys
import json
import glob
import socket
import threading
import datetime
import colorsys
import time
import tkinter as tk
from tkinter import filedialog, messagebox

APP_PORT = 47891

THEMES = {
    "midnight_cyan": {
        "label": "Midnight Cyan",
        "bg_main": "#0b1118",
        "bg_panel": "#0f1722",
        "bg_input": "#142030",
        "border": "#2ad4eb",
        "gutter_bg": "#0f1722",
        "gutter_divider": "#172638",
        "accent": "#38e8ff",
        "text_fg": "#e2eef8",
        "muted_fg": "#5c768a",
        "highlight_bg": "#38e8ff",
        "highlight_fg": "#06101a",
        "marker_row_bg": "#102838",
        "search_hit_bg": "#1d4ed8",
        "search_hit_fg": "#ffffff",
        "search_active_bg": "#f59e0b",
        "search_active_fg": "#06101a",
        "pill_active_fg": "#06101a",
        "status_ok_fg": "#38e8ff",
        "editor_font": ("Consolas", 11),
        "gutter_font": ("Consolas", 11),
        "line_spacing": 1,
    },
    "warm_beech": {
        "label": "Warm Beech",
        "bg_main": "#f4efe6",
        "bg_panel": "#e7dece",
        "bg_input": "#ddd1bc",
        "border": "#bfa988",
        "gutter_bg": "#eef0f2",
        "gutter_divider": "#cfd6de",
        "accent": "#8c3d08",
        "text_fg": "#1e1812",
        "muted_fg": "#6b7685",
        "highlight_bg": "#9c470c",
        "highlight_fg": "#fffdf9",
        "marker_row_bg": "#e4ebf2",
        "search_hit_bg": "#d8be92",
        "search_hit_fg": "#1e1812",
        "search_active_bg": "#7c2d12",
        "search_active_fg": "#fffdf9",
        "pill_active_fg": "#fffdf9",
        "status_ok_fg": "#1f6e3d",
        "editor_font": ("Cascadia Mono", 12),
        "gutter_font": ("Cascadia Mono", 11),
        "line_spacing": 3,
    },
}


# ---------------------------------------------------------------------------
# Generated themes: 15 backgrounds x 9 accents = 135 skins.
# Every background brings its own text colour and font, every accent drives the
# selection, search, markers and borders.
# ---------------------------------------------------------------------------
THEME_BACKGROUNDS = {
    # dark
    "ink":       {"label": "Ink",       "dark": True,  "bg": "#0a0d14", "panel": "#0e131d", "input": "#141b28", "text": "#dfe7f5", "muted": "#6d7b94", "font": ("Consolas", 11), "gutter": ("Consolas", 11), "spacing": 1},
    "charcoal":  {"label": "Charcoal",  "dark": True,  "bg": "#141414", "panel": "#1b1b1b", "input": "#242424", "text": "#e6e1d8", "muted": "#7a756c", "font": ("Cascadia Mono", 11), "gutter": ("Cascadia Mono", 10), "spacing": 2},
    "midnight":  {"label": "Midnight",  "dark": True,  "bg": "#0b1020", "panel": "#101730", "input": "#18213f", "text": "#cfd8ff", "muted": "#6877ad", "font": ("Consolas", 11), "gutter": ("Consolas", 11), "spacing": 1},
    "forest":    {"label": "Forest",    "dark": True,  "bg": "#0b1510", "panel": "#101d16", "input": "#17291f", "text": "#d6f0dd", "muted": "#678a73", "font": ("Lucida Console", 10), "gutter": ("Lucida Console", 9), "spacing": 2},
    "wine":      {"label": "Wine",      "dark": True,  "bg": "#170a10", "panel": "#20101a", "input": "#2c1824", "text": "#f5dce6", "muted": "#9a6d82", "font": ("Consolas", 12), "gutter": ("Consolas", 11), "spacing": 2},
    "espresso":  {"label": "Espresso",  "dark": True,  "bg": "#17100b", "panel": "#1f1610", "input": "#2b1f16", "text": "#f1e3d0", "muted": "#947d66", "font": ("Courier New", 11), "gutter": ("Courier New", 10), "spacing": 2},
    "ocean":     {"label": "Ocean",     "dark": True,  "bg": "#07161a", "panel": "#0b1f25", "input": "#112d35", "text": "#d3f1f5", "muted": "#5f95a0", "font": ("Cascadia Mono", 11), "gutter": ("Cascadia Mono", 10), "spacing": 1},
    "aubergine": {"label": "Aubergine", "dark": True,  "bg": "#140c1c", "panel": "#1c1228", "input": "#271a38", "text": "#eadcf8", "muted": "#8d74b0", "font": ("Consolas", 11), "gutter": ("Consolas", 11), "spacing": 2},
    "graphite":  {"label": "Graphite",  "dark": True,  "bg": "#1c1f24", "panel": "#23272d", "input": "#2c3138", "text": "#dde1e7", "muted": "#808896", "font": ("Cascadia Mono", 12), "gutter": ("Cascadia Mono", 11), "spacing": 1},
    "obsidian":  {"label": "Obsidian",  "dark": True,  "bg": "#000000", "panel": "#080808", "input": "#121212", "text": "#ffffff", "muted": "#7a7a7a", "font": ("Consolas", 12), "gutter": ("Consolas", 11), "spacing": 1},
    # light
    "paper":     {"label": "Paper",     "dark": False, "bg": "#fafaf7", "panel": "#efefe9", "input": "#e4e4dc", "text": "#1a1a17", "muted": "#74746a", "font": ("Cascadia Mono", 12), "gutter": ("Cascadia Mono", 11), "spacing": 3},
    "linen":     {"label": "Linen",     "dark": False, "bg": "#f6f0e6", "panel": "#ebe2d2", "input": "#dfd3bf", "text": "#2a2118", "muted": "#7d6d57", "font": ("Consolas", 12), "gutter": ("Consolas", 11), "spacing": 3},
    "mist":      {"label": "Mist",      "dark": False, "bg": "#eef3f7", "panel": "#e1e9f0", "input": "#d3dee8", "text": "#15222f", "muted": "#586b7e", "font": ("Cascadia Mono", 12), "gutter": ("Cascadia Mono", 11), "spacing": 3},
    "sage":      {"label": "Sage",      "dark": False, "bg": "#eff3ea", "panel": "#e2e9da", "input": "#d3ddc8", "text": "#1b261a", "muted": "#5f7358", "font": ("Lucida Console", 11), "gutter": ("Lucida Console", 10), "spacing": 3},
    "blush":     {"label": "Blush",     "dark": False, "bg": "#f8eef0", "panel": "#eddde1", "input": "#e1ccd2", "text": "#2b1519", "muted": "#80626a", "font": ("Cascadia Mono", 12), "gutter": ("Cascadia Mono", 11), "spacing": 3},
}

THEME_ACCENTS = [
    ("Cyan", 188), ("Mint", 160), ("Lime", 85), ("Amber", 40), ("Orange", 22),
    ("Coral", 356), ("Pink", 328), ("Violet", 270), ("Blue", 218),
]


def _hls_hex(hue, light, sat):
    r, g, b = colorsys.hls_to_rgb((hue % 360) / 360.0, max(0.0, min(1.0, light)), max(0.0, min(1.0, sat)))
    return "#{:02x}{:02x}{:02x}".format(round(r * 255), round(g * 255), round(b * 255))


def _blend(hex_a, hex_b, amount):
    """Mix hex_b into hex_a by `amount` (0 = all a, 1 = all b)."""
    a = [int(hex_a[i:i + 2], 16) for i in (1, 3, 5)]
    b = [int(hex_b[i:i + 2], 16) for i in (1, 3, 5)]
    return "#{:02x}{:02x}{:02x}".format(*(round(x * (1 - amount) + y * amount) for x, y in zip(a, b)))


def _rel_luminance(hex_color):
    def lin(c):
        c = c / 255.0
        return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4
    r, g, b = (int(hex_color[i:i + 2], 16) for i in (1, 3, 5))
    return 0.2126 * lin(r) + 0.7152 * lin(g) + 0.0722 * lin(b)


def _contrast(hex_a, hex_b):
    hi, lo = sorted((_rel_luminance(hex_a), _rel_luminance(hex_b)), reverse=True)
    return (hi + 0.05) / (lo + 0.05)


def _readable_fg(bg_hex):
    """Near-black or white, whichever reads better on bg_hex."""
    dark_fg, light_fg = "#06101a", "#ffffff"
    return dark_fg if _contrast(dark_fg, bg_hex) >= _contrast(light_fg, bg_hex) else light_fg


def _readable_accent(hue, light, sat, against_hex, dark_theme, minimum=4.5):
    """Nudge the accent's lightness until it is readable on the given colour."""
    step = 0.02 if dark_theme else -0.02
    for _ in range(40):
        color = _hls_hex(hue, light, sat)
        if _contrast(color, against_hex) >= minimum:
            return color
        light += step
        if not 0.0 <= light <= 1.0:
            break
    return _hls_hex(hue, max(0.0, min(1.0, light)), sat)


def _build_generated_theme(bg, accent_name, hue):
    dark = bg["dark"]
    accent = _readable_accent(hue, 0.62 if dark else 0.30, 0.90 if dark else 0.80, bg["input"], dark)
    muted = bg["muted"]
    for _ in range(10):
        if _contrast(muted, bg["input"]) >= 3.2:
            break
        muted = _blend(muted, bg["text"], 0.12)
    # Both search states stay within the selected accent family.  The active
    # result is a stronger accent tint, not a complementary hue (which could
    # make an amber theme look blue, for example).
    hit_bg = _blend(bg["bg"], accent, 0.24 if dark else 0.20)
    active_bg = _blend(bg["bg"], accent, 0.72 if dark else 0.48)
    return {
        "label": f"{bg['label']} {accent_name}",
        "bg_main": bg["bg"],
        "bg_panel": bg["panel"],
        "bg_input": bg["input"],
        "border": _blend(bg["panel"], accent, 0.45 if dark else 0.40),
        "gutter_bg": bg["panel"] if dark else _blend(bg["panel"], bg["bg"], 0.5),
        "gutter_divider": bg["input"],
        "accent": accent,
        "text_fg": bg["text"],
        "muted_fg": muted,
        "highlight_bg": accent,
        "highlight_fg": _readable_fg(accent),
        "marker_row_bg": _blend(bg["bg"], accent, 0.14),
        "search_hit_bg": hit_bg,
        "search_hit_fg": _readable_fg(hit_bg),
        "search_active_bg": active_bg,
        "search_active_fg": _readable_fg(active_bg),
        "pill_active_fg": _readable_fg(accent),
        "status_ok_fg": accent,
        "editor_font": bg["font"],
        "gutter_font": bg["gutter"],
        "line_spacing": bg["spacing"],
    }


THEME_GROUPS = {bg_key: [] for bg_key in THEME_BACKGROUNDS}
for _bg_key, _bg in THEME_BACKGROUNDS.items():
    for _accent_name, _hue in THEME_ACCENTS:
        _key = f"gen_{_bg_key}_{_accent_name.lower()}"  # prefix keeps them apart from the original skins
        THEMES[_key] = _build_generated_theme(_bg, _accent_name, _hue)
        THEME_GROUPS[_bg_key].append(_key)
# Keep the two original themes consistent with the generated theme system:
# ordinary matches use a visible tint of that theme's accent, never a fixed blue.
for _legacy_key in ("midnight_cyan", "warm_beech"):
    _legacy_theme = THEMES[_legacy_key]
    _legacy_hit = _blend(
        _legacy_theme["bg_main"], _legacy_theme["accent"],
        0.42 if _rel_luminance(_legacy_theme["bg_main"]) < 0.25 else 0.34,
    )
    _legacy_theme["search_hit_bg"] = _legacy_hit
    _legacy_theme["search_hit_fg"] = _readable_fg(_legacy_hit)

THEME_ORDER = ["midnight_cyan", "warm_beech"] + [k for keys in THEME_GROUPS.values() for k in keys]


# Independent Windows title-bar and scrollbar skins (separate from editor themes).
FRAME_SKINS = {
    "porcelain": ("Porcelain", "#f4f1ea", "#242424", "#c9c3b8", "#e8e4dc", "#6e685f"),
    "snow": ("Snow White", "#ffffff", "#202020", "#d8d8d8", "#f2f2f2", "#777777"),
    "slate": ("Silver Slate", "#cbd2d9", "#17202a", "#8995a1", "#e0e5e9", "#65717c"),
    "midnight": ("Midnight", "#171b2b", "#f4f5ff", "#343b58", "#252b40", "#69738f"),
    "graphite": ("Graphite", "#292d33", "#f1f3f5", "#4a5059", "#383e46", "#737d89"),
    "black": ("Obsidian Black", "#08090b", "#ffffff", "#292c31", "#17191d", "#555b64"),
    "ocean": ("Ocean Blue", "#12364a", "#f1fbff", "#28627d", "#1c4b63", "#4d8da8"),
    "sky": ("Sky Blue", "#c7e8f7", "#102b3a", "#83b9d1", "#e3f5fc", "#78a9bf"),
    "mint": ("Mint", "#bce8d7", "#12382b", "#78bda4", "#ddf5eb", "#6da88f"),
    "emerald": ("Emerald", "#105b45", "#f2fff9", "#238568", "#1b765b", "#56ad91"),
    "forest": ("Forest", "#183b2b", "#f3fff5", "#356b4e", "#254d37", "#6a9c7c"),
    "sage": ("Sage", "#dce6d2", "#253323", "#a4b69a", "#edf3e8", "#8b9c82"),
    "lavender": ("Lavender", "#dcd3f2", "#30234b", "#aa9acb", "#eee9fa", "#9b8abf"),
    "violet": ("Royal Violet", "#49316d", "#ffffff", "#76569e", "#5c4082", "#9a7bc0"),
    "rose": ("Rose", "#f1cbd4", "#48232d", "#d39aa8", "#fae5e9", "#c28b99"),
    "berry": ("Berry", "#632b4c", "#fff5fa", "#91496f", "#79385b", "#bd7599"),
    "coral": ("Coral", "#f4c2b5", "#48251e", "#d99b8c", "#fbe3dc", "#c98b7d"),
    "amber": ("Amber", "#f2d39a", "#3e2b0d", "#d2ad64", "#faedcf", "#c19a50"),
    "copper": ("Copper", "#9b5838", "#fff8f2", "#c17a56", "#b66d49", "#d49a79"),
    "cherry": ("Cherry Red", "#7b2634", "#fff7f7", "#a94b59", "#923543", "#d27a85"),
}


def get_app_dir():
    if getattr(sys, "frozen", False):
        return os.path.dirname(os.path.abspath(sys.executable))
    return os.path.dirname(os.path.abspath(__file__))


def get_resource_dir():
    if getattr(sys, "frozen", False) and hasattr(sys, "_MEIPASS"):
        return sys._MEIPASS
    return os.path.dirname(os.path.abspath(__file__))


def forward_to_existing_instance(filepath):
    try:
        # This process was just started by the user's double-click, so Windows lets it
        # hand foreground rights to the already-running notepad (like Notepad++ does).
        import ctypes
        ctypes.windll.user32.AllowSetForegroundWindow(0xFFFFFFFF)  # ASFW_ANY
    except Exception:
        pass
    try:
        with socket.create_connection(("127.0.0.1", APP_PORT), timeout=0.35) as sock:
            payload = filepath if filepath else "__FOCUS__"
            sock.sendall(payload.encode("utf-8"))
        return True
    except Exception:
        return False


class SkinScrollbar(tk.Canvas):
    """Canvas-drawn scrollbar so its track and thumb can be recolored on Windows."""
    def __init__(self, master, orient, command=None, **kwargs):
        self.orient = orient
        self.command = command
        self.first = 0.0
        self.last = 1.0
        self.trough_color = "#e8e4dc"
        self.thumb_color = "#6e685f"
        self.active_color = "#242424"
        self.border_color = "#c9c3b8"
        self._drag_offset = None
        width = 15 if orient == tk.VERTICAL else 15
        super().__init__(master, width=width if orient == tk.VERTICAL else 1,
                         height=width if orient == tk.HORIZONTAL else 1,
                         bg=self.trough_color, bd=0, highlightthickness=0,
                         relief=tk.FLAT, **kwargs)
        self.bind("<Configure>", self._draw)
        self.bind("<Button-1>", self._press)
        self.bind("<B1-Motion>", self._drag)
        self.bind("<ButtonRelease-1>", self._release)
        self.bind("<Enter>", self._enter)
        self.bind("<Leave>", self._leave)
        self._hover = False

    def configure_palette(self, trough, thumb, active, border):
        self.trough_color, self.thumb_color = trough, thumb
        self.active_color, self.border_color = active, border
        self.configure(bg=trough)
        self._draw()

    def set(self, first, last):
        try:
            self.first, self.last = float(first), float(last)
        except (TypeError, ValueError):
            self.first, self.last = 0.0, 1.0
        self._draw()

    def _geometry(self):
        length = self.winfo_height() if self.orient == tk.VERTICAL else self.winfo_width()
        cross = self.winfo_width() if self.orient == tk.VERTICAL else self.winfo_height()
        length = max(1, length)
        start = int(self.first * length)
        end = int(self.last * length)
        min_thumb = min(24, length)
        if end - start < min_thumb:
            end = min(length, start + min_thumb)
        start = max(0, min(start, max(0, length - min_thumb)))
        return length, cross, start, max(start + 1, end)

    def _draw(self, _event=None):
        if not self.winfo_exists():
            return
        self.delete("all")
        length, cross, start, end = self._geometry()
        pad = 2
        if self.orient == tk.VERTICAL:
            self.create_rectangle(pad, start + 1, max(pad + 1, cross - pad), end - 1,
                                  fill=self.active_color if self._hover else self.thumb_color,
                                  outline=self.border_color, width=1, tags="thumb")
        else:
            self.create_rectangle(start + 1, pad, end - 1, max(pad + 1, cross - pad),
                                  fill=self.active_color if self._hover else self.thumb_color,
                                  outline=self.border_color, width=1, tags="thumb")

    def _position(self, event):
        return event.y if self.orient == tk.VERTICAL else event.x

    def _press(self, event):
        if self.winfo_toplevel().focus_displayof() is None:
            self._drag_offset = None
            return "break"
        length, _cross, start, end = self._geometry()
        pos = self._position(event)
        if start <= pos <= end:
            self._drag_offset = pos - start
        elif self.command:
            target = max(0.0, min(1.0, pos / max(1, length)))
            self.command("moveto", target)
            self._drag_offset = (end - start) // 2

    def _drag(self, event):
        if self.winfo_toplevel().focus_displayof() is None or self._drag_offset is None or not self.command:
            return "break"
        length, _cross, _start, end = self._geometry()
        thumb_len = max(1, end - _start)
        pos = self._position(event) - self._drag_offset
        fraction = max(0.0, min(1.0, pos / max(1, length - thumb_len)))
        self.command("moveto", fraction)

    def _release(self, _event):
        self._drag_offset = None

    def _enter(self, _event):
        self._hover = True
        self._draw()

    def _leave(self, _event):
        self._hover = False
        self._draw()


class AmelieNotepad:
    def __init__(self, root, initial_file=None):
        self.root = root
        self.app_dir = get_app_dir()
        self.res_dir = get_resource_dir()
        self.backup_dir = os.path.join(self.app_dir, "Backups")
        self.settings_path = os.path.join(self.app_dir, "AmelieNotepad_settings.json")
        os.makedirs(self.backup_dir, exist_ok=True)

        self.settings = self._load_settings()
        self.current_theme_key = self.settings.get("theme", "midnight_cyan")
        if self.current_theme_key not in THEMES:
            self.current_theme_key = "midnight_cyan"
        self.always_on_top = bool(self.settings.get("always_on_top", True))
        self.current_frame_skin = self.settings.get("frame_skin", "porcelain")
        if self.current_frame_skin not in FRAME_SKINS:
            self.current_frame_skin = "porcelain"
        self.bear_toggle_on = bool(self.settings.get("bear_toggle_on", False))

        self.current_file = None
        self.saved_lines = []
        self.marked_lines = set()
        self.protected_range = None
        self.is_dragging = False
        self.drag_anchor = None
        self.drag_last_x = 0
        self.drag_last_y = 0
        self.drag_scroll_job = None
        self.search_matches = []
        self.current_match_idx = -1
        self._last_clipboard = ""
        self._topmost_guard_job = None
        self._focus_lost_at = 0.0
        self._refocus_pending = False
        self.opened_text = None

        self.editor_font = ("Consolas", 11)
        self.gutter_font = ("Consolas", 11)
        self.ui_font = ("Segoe UI", 9)
        self.ui_font_bold = ("Segoe UI", 9, "bold")

        self.root.title("AmelieNotepad")
        self.root.geometry(self.settings.get("window_geometry", "980x660"))
        self.root.minsize(640, 400)

        self._apply_window_icons()
        self._build_ui()
        self._apply_theme(self.current_theme_key, save=False)
        self._apply_frame_skin(self.current_frame_skin, save=False)
        self._apply_topmost(self.always_on_top, save=False)
        # Restore the previous maximized state after the window has been created.
        if self.settings.get("window_state") == "zoomed":
            try:
                self.root.state("zoomed")
            except Exception:
                pass
        self._bind_events()
        self._start_ipc_server()
        self._schedule_topmost_guard()

        if initial_file and os.path.isfile(initial_file):
            self.load_file(initial_file, skip_switch_save=True)
        else:
            self._set_saved_snapshot()
            self._update_title()
            self._redraw_gutter()
            self._update_cursor_status()

    def _load_settings(self):
        try:
            if os.path.isfile(self.settings_path):
                with open(self.settings_path, "r", encoding="utf-8") as f:
                    return json.load(f)
        except Exception:
            pass
        return {}

    def _save_settings(self):
        try:
            data = {
                "theme": self.current_theme_key,
                "always_on_top": self.always_on_top,
                "frame_skin": self.current_frame_skin,
                "bear_toggle_on": self.bear_toggle_on,
                "window_geometry": self.settings.get("window_geometry", "980x660"),
                "window_state": self.settings.get("window_state", "normal"),
            }
            with open(self.settings_path, "w", encoding="utf-8") as f:
                json.dump(data, f, indent=2)
        except Exception:
            pass

    @property
    def theme(self):
        return THEMES[self.current_theme_key]

    def _resolve_font(self, preferred_font):
        family, size = preferred_font
        try:
            import tkinter.font as tkfont
            available = {f.lower() for f in tkfont.families(self.root)}
            if family.lower() in available:
                return (family, size)
            for fallback in ("Cascadia Code", "Segoe UI", "Consolas"):
                if fallback.lower() in available:
                    return (fallback, size)
        except Exception:
            pass
        return ("Consolas", size)

    def _apply_window_icons(self):
        ico_path = os.path.join(self.res_dir, "AmelieNotepad.ico")
        if not os.path.isfile(ico_path):
            ico_path = os.path.join(self.app_dir, "AmelieNotepad.ico")
        png_path = os.path.join(self.res_dir, "AmelieNotepad.png")
        if not os.path.isfile(png_path):
            png_path = os.path.join(self.app_dir, "AmelieNotepad.png")

        if os.path.isfile(ico_path):
            try:
                self.root.iconbitmap(ico_path)
            except Exception:
                pass
            try:
                import ctypes
                hwnd = self._get_top_hwnd()
                IMAGE_ICON = 1
                LR_LOADFROMFILE = 0x00000010
                WM_SETICON = 0x0080
                ICON_SMALL = 0
                ICON_BIG = 1
                hicon_big = ctypes.windll.user32.LoadImageW(0, ico_path, IMAGE_ICON, 48, 48, LR_LOADFROMFILE)
                hicon_small = ctypes.windll.user32.LoadImageW(0, ico_path, IMAGE_ICON, 16, 16, LR_LOADFROMFILE)
                if hicon_big:
                    ctypes.windll.user32.SendMessageW(hwnd, WM_SETICON, ICON_BIG, hicon_big)
                if hicon_small:
                    ctypes.windll.user32.SendMessageW(hwnd, WM_SETICON, ICON_SMALL, hicon_small)
            except Exception:
                pass

        self._status_icon = None
        if os.path.isfile(png_path):
            try:
                full_img = tk.PhotoImage(file=png_path)
                self.root.iconphoto(True, full_img)
                self._full_icon_img = full_img
                factor = max(1, full_img.width() // 16)
                self._status_icon = full_img.subsample(factor, factor)
                btn_factor = max(1, full_img.width() // 96)
                self._bear_btn_icon = full_img.subsample(btn_factor, btn_factor)
            except Exception:
                pass

    def _get_top_hwnd(self):
        try:
            import ctypes
            wid = self.root.winfo_id()
            GA_ROOT = 2
            top = ctypes.windll.user32.GetAncestor(wid, GA_ROOT)
            if top:
                return top
            parent = ctypes.windll.user32.GetParent(wid)
            return parent if parent else wid
        except Exception:
            return self.root.winfo_id()

    def _build_ui(self):
        t = self.theme

        self.top_bar = tk.Frame(self.root, bg=t["bg_panel"], height=34)
        self.top_bar.pack(side=tk.TOP, fill=tk.X)
        self.top_bar.pack_propagate(False)

        self.top_border = tk.Frame(self.root, bg=t["border"], height=1)
        self.top_border.pack(side=tk.TOP, fill=tk.X)

        btn_style = {
            "bg": t["bg_panel"],
            "fg": t["text_fg"],
            "activebackground": t["bg_input"],
            "activeforeground": t["accent"],
            "bd": 0,
            "padx": 9,
            "pady": 4,
            "font": self.ui_font,
            "cursor": "hand2",
        }

        self.top_buttons = []
        for label, cmd, pad in [
            ("Open", self.open_file_dialog, (6, 2)),
            ("Save As", self.save_as_file, 2),
            ("Restore (Ctrl+R)", self.restore_opened_version, 2),
        ]:
            b = tk.Button(self.top_bar, text=label, command=cmd, **btn_style)
            b.pack(side=tk.LEFT, padx=pad)
            self.top_buttons.append(b)

        self.pin_btn = tk.Button(self.top_bar, text="Pin: ON", command=self.toggle_topmost, **btn_style)
        self.pin_btn.pack(side=tk.LEFT, padx=2)

        self.theme_btn = tk.Button(self.top_bar, text="Theme: Midnight Cyan", command=self._show_theme_menu, **btn_style)
        self.theme_btn.pack(side=tk.LEFT, padx=2)

        self.frame_skin_btn = tk.Button(self.top_bar, text="Frame: Porcelain", command=self._show_frame_skin_menu, **btn_style)
        self.frame_skin_btn.pack(side=tk.LEFT, padx=2)

        self.bear_toggle_btn = tk.Button(
            self.top_bar,
            text="Bear: ON" if self.bear_toggle_on else "Bear: OFF",
            command=self._toggle_bear_in_editor,
            **btn_style,
        )
        self.bear_toggle_btn.pack(side=tk.RIGHT, padx=6)

        self.top_hint = tk.Label(
            self.top_bar,
            text="",
            bg=t["bg_panel"],
            fg=t["muted_fg"],
            font=self.ui_font,
        )
        self.top_hint.pack(side=tk.RIGHT, padx=4)

        self.search_bar = tk.Frame(self.root, bg=t["bg_panel"])
        self.search_border = tk.Frame(self.root, bg=t["border"], height=1)

        self.search_lbl = tk.Label(self.search_bar, text="Find:", bg=t["bg_panel"], fg=t["accent"], font=self.ui_font_bold)
        self.search_lbl.pack(side=tk.LEFT, padx=(10, 4), pady=4)

        self.search_var = tk.StringVar()
        self.search_entry = tk.Entry(
            self.search_bar,
            textvariable=self.search_var,
            exportselection=False,
            bg=t["bg_input"],
            fg=t["text_fg"],
            insertbackground=t["accent"],
            selectbackground=t["highlight_bg"],
            selectforeground=t["highlight_fg"],
            relief=tk.FLAT,
            font=self.ui_font,
            width=26,
        )

        self.search_entry.pack(side=tk.LEFT, padx=4, pady=4, ipady=2)

        self.search_prev_btn = tk.Button(self.search_bar, text="Prev", command=self.prev_match, **btn_style)
        self.search_prev_btn.pack(side=tk.LEFT, padx=1)

        self.search_next_btn = tk.Button(self.search_bar, text="Next", command=self.next_match, **btn_style)
        self.search_next_btn.pack(side=tk.LEFT, padx=1)

        self.search_count_lbl = tk.Label(
            self.search_bar, text="0 matches", bg=t["bg_panel"], fg=t["muted_fg"], font=self.ui_font
        )
        self.search_count_lbl.pack(side=tk.LEFT, padx=6)

        self.search_pills_frame = tk.Frame(self.search_bar, bg=t["bg_panel"])
        self.search_pills_frame.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=4)

        self.search_close_btn = tk.Button(self.search_bar, text="✕", command=self.hide_search, **btn_style)
        self.search_close_btn.pack(side=tk.RIGHT, padx=6)

        self.goto_bar = tk.Frame(self.root, bg=t["bg_panel"])
        self.goto_border = tk.Frame(self.root, bg=t["border"], height=1)

        self.goto_lbl = tk.Label(self.goto_bar, text="Go to line:", bg=t["bg_panel"], fg=t["accent"], font=self.ui_font_bold)
        self.goto_lbl.pack(side=tk.LEFT, padx=(10, 4), pady=4)

        self.goto_var = tk.StringVar()
        self.goto_entry = tk.Entry(
            self.goto_bar,
            textvariable=self.goto_var,
            exportselection=False,
            bg=t["bg_input"],
            fg=t["text_fg"],
            insertbackground=t["accent"],
            selectbackground=t["highlight_bg"],
            selectforeground=t["highlight_fg"],
            relief=tk.FLAT,
            font=self.ui_font,
            width=12,
        )
        self.goto_entry.pack(side=tk.LEFT, padx=4, pady=4, ipady=2)

        self.goto_jump_btn = tk.Button(self.goto_bar, text="Jump", command=self.execute_goto, **btn_style)
        self.goto_jump_btn.pack(side=tk.LEFT, padx=2)

        self.goto_close_btn = tk.Button(self.goto_bar, text="✕", command=self.hide_goto, **btn_style)
        self.goto_close_btn.pack(side=tk.RIGHT, padx=6)

        self.bottom_border = tk.Frame(self.root, bg=t["border"], height=1)
        self.bottom_border.pack(side=tk.BOTTOM, fill=tk.X)

        self.status_bar = tk.Frame(self.root, bg=t["bg_panel"], height=24)
        self.status_bar.pack(side=tk.BOTTOM, fill=tk.X)
        self.status_bar.pack_propagate(False)

        self.status_icon_lbl = None
        if self._status_icon:
            self.status_icon_lbl = tk.Label(self.status_bar, image=self._status_icon, bg=t["bg_panel"])
            self.status_icon_lbl.pack(side=tk.LEFT, padx=(8, 4))

        self.status_left = tk.Label(
            self.status_bar,
            text="AmelieNotepad v20",
            bg=t["bg_panel"],
            fg=t["accent"],
            font=self.ui_font_bold,
        )
        self.status_left.pack(side=tk.LEFT, padx=(2, 8))

        self.status_mid = tk.Label(
            self.status_bar,
            text="F2: Mark | F3: Next Mark | F5: Start of Line | Esc: Clear",
            bg=t["bg_panel"],
            fg=t["muted_fg"],
            font=self.ui_font,
        )
        self.status_mid.pack(side=tk.LEFT, padx=6)

        self.status_right = tk.Label(
            self.status_bar,
            text="Ln 1, Col 1 | UTF-8",
            bg=t["bg_panel"],
            fg=t["text_fg"],
            font=self.ui_font,
        )
        self.status_right.pack(side=tk.RIGHT, padx=10)

        # Complete full-app themed editor & note area
        self.editor_container = tk.Frame(self.root, bg=t["bg_main"])
        self.editor_container.pack(side=tk.TOP, fill=tk.BOTH, expand=True)

        self.gutter = tk.Canvas(
            self.editor_container,
            width=56,
            bg=t["gutter_bg"],
            highlightthickness=0,
            bd=0,
        )
        self.gutter.pack(side=tk.LEFT, fill=tk.Y)

        self.gutter_divider = tk.Frame(self.editor_container, bg=t["gutter_divider"], width=1)
        self.gutter_divider.pack(side=tk.LEFT, fill=tk.Y)

        self.v_scroll = SkinScrollbar(self.editor_container, orient=tk.VERTICAL)
        self.v_scroll.pack(side=tk.RIGHT, fill=tk.Y)

        

        self.h_scroll = SkinScrollbar(self.editor_container, orient=tk.HORIZONTAL)
        self.h_scroll.pack(side=tk.BOTTOM, fill=tk.X)

        self.text = tk.Text(
            self.editor_container,
            bg=t["bg_main"],
            fg=t["text_fg"],
            exportselection=False,
            insertbackground=t["accent"],
            insertwidth=2,
            selectbackground=t["highlight_bg"],
            selectforeground=t["highlight_fg"],
            font=self.editor_font,
            spacing1=t["line_spacing"],
            spacing3=t["line_spacing"],
            undo=True,
            maxundo=-1,
            wrap=tk.NONE,
            bd=0,
            padx=10,
            pady=8,
            yscrollcommand=self._on_text_yscroll,
            xscrollcommand=self.h_scroll.set,
        )
        self.text.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

        if self._status_icon:
            self.floating_bear = tk.Label(
                self.editor_container,
                image=self._bear_btn_icon,
                bg=t["bg_panel"],
                bd=1,
                relief=tk.SOLID,
                cursor="hand2",
            )
        else:
            self.floating_bear = tk.Label(
                self.editor_container,
                text="🧸",
                bg=t["bg_panel"],
                fg=t["accent"],
                font=("Segoe UI Emoji", 14),
                bd=1,
                relief=tk.SOLID,
                cursor="hand2",
            )
        for seq in ("<ButtonPress-1>", "<ButtonRelease-1>", "<B1-Motion>", "<Double-Button-1>"):
            self.floating_bear.bind(seq, self._focus_editor_only)

        if self.bear_toggle_on:
            self.floating_bear.place(relx=1.0, x=-34, y=10, anchor="ne")
            self.floating_bear.lift()

        self.v_scroll.command = self._on_scrollbar_y
        self.h_scroll.command = self.text.xview

    def _apply_theme(self, theme_key, save=True):
        if theme_key not in THEMES:
            return
        self.current_theme_key = theme_key
        t = self.theme

        self.editor_font = self._resolve_font(t["editor_font"])
        self.gutter_font = self._resolve_font(t["gutter_font"])

        self.root.configure(bg=t["bg_main"])
        self.top_bar.configure(bg=t["bg_panel"])
        self.top_border.configure(bg=t["border"])
        self.bottom_border.configure(bg=t["border"])
        self.status_bar.configure(bg=t["bg_panel"])
        self.editor_container.configure(bg=t["bg_main"])
        self.gutter.configure(bg=t["gutter_bg"])
        self.gutter_divider.configure(bg=t["gutter_divider"])

        btn_cfg = {
            "bg": t["bg_panel"],
            "fg": t["text_fg"],
            "activebackground": t["bg_input"],
            "activeforeground": t["accent"],
        }
        for b in self.top_buttons + [
            self.bear_toggle_btn,
            self.theme_btn,
            self.frame_skin_btn,
            self.search_prev_btn,
            self.search_next_btn,
            self.search_close_btn,
            self.goto_jump_btn,
            self.goto_close_btn,
        ]:
            b.configure(**btn_cfg)

        self.theme_btn.configure(text=f"Theme: {t['label']}")
        self._refresh_pin_button_style()

        self.top_hint.configure(bg=t["bg_panel"], fg=t["muted_fg"])
        self.floating_bear.configure(bg=t["bg_panel"])
        self.search_bar.configure(bg=t["bg_panel"])
        self.search_border.configure(bg=t["border"])
        self.search_lbl.configure(bg=t["bg_panel"], fg=t["accent"])
        self.search_entry.configure(
            bg=t["bg_input"],
            fg=t["text_fg"],
            insertbackground=t["accent"],
            selectbackground=t["highlight_bg"],
            selectforeground=t["highlight_fg"],
        )
        self.search_count_lbl.configure(bg=t["bg_panel"], fg=t["muted_fg"])
        self.search_pills_frame.configure(bg=t["bg_panel"])

        self.goto_bar.configure(bg=t["bg_panel"])
        self.goto_border.configure(bg=t["border"])
        self.goto_lbl.configure(bg=t["bg_panel"], fg=t["accent"])
        self.goto_entry.configure(
            bg=t["bg_input"],
            fg=t["text_fg"],
            insertbackground=t["accent"],
            selectbackground=t["highlight_bg"],
            selectforeground=t["highlight_fg"],
        )

        if self.status_icon_lbl:
            self.status_icon_lbl.configure(bg=t["bg_panel"])
        self.status_left.configure(bg=t["bg_panel"], fg=t["accent"])
        self.status_mid.configure(bg=t["bg_panel"], fg=t["muted_fg"])
        self.status_right.configure(bg=t["bg_panel"], fg=t["text_fg"])

        self.text.configure(
            bg=t["bg_main"],
            fg=t["text_fg"],
            font=self.editor_font,
            spacing1=t["line_spacing"],
            spacing3=t["line_spacing"],
            insertbackground=t["accent"],
            selectbackground=t["highlight_bg"],
            selectforeground=t["highlight_fg"],
        )

        self.text.tag_configure("protected_hl", background=t["highlight_bg"], foreground=t["highlight_fg"])
        self.text.tag_configure("marked_line", background=t["marker_row_bg"])
        self.text.tag_configure("search_hit", background=t["search_hit_bg"], foreground=t["search_hit_fg"])
        self.text.tag_configure("search_active", background=t["search_active_bg"], foreground=t["search_active_fg"])

        if self.search_bar.winfo_ismapped():
            self.update_search_matches()
        self.root.after_idle(self._redraw_gutter)

        if save:
            self._save_settings()

    def toggle_theme(self):
        """Cycle to the next theme in the list."""
        try:
            idx = THEME_ORDER.index(self.current_theme_key)
        except ValueError:
            idx = -1
        self._apply_theme(THEME_ORDER[(idx + 1) % len(THEME_ORDER)], save=True)

    def _build_theme_menu(self):
        menu = tk.Menu(self.root, tearoff=0)
        for key in ("midnight_cyan", "warm_beech"):
            menu.add_command(label=THEMES[key]["label"], command=lambda k=key: self._apply_theme(k, save=True))
        menu.add_separator()
        menu.add_command(label="Next theme", command=self.toggle_theme)
        menu.add_command(label="Random theme", command=self.random_theme)
        menu.add_separator()
        for bg_key, keys in THEME_GROUPS.items():
            sub = tk.Menu(menu, tearoff=0)
            for key in keys:
                sub.add_command(label=THEMES[key]["label"], command=lambda k=key: self._apply_theme(k, save=True))
            menu.add_cascade(label=f"{THEME_BACKGROUNDS[bg_key]['label']} ({len(keys)})", menu=sub)
        self.theme_menu = menu

    def random_theme(self):
        import random
        choices = [k for k in THEME_ORDER if k != self.current_theme_key]
        self._apply_theme(random.choice(choices), save=True)

    def _show_theme_menu(self):
        if getattr(self, "theme_menu", None) is None:
            self._build_theme_menu()
        x = self.theme_btn.winfo_rootx()
        y = self.theme_btn.winfo_rooty() + self.theme_btn.winfo_height()
        try:
            self.theme_menu.tk_popup(x, y)
        finally:
            self.theme_menu.grab_release()

    def _apply_frame_skin(self, skin_key, save=True):
        """Apply an independent title-bar and scrollbar palette."""
        if skin_key not in FRAME_SKINS:
            return
        self.current_frame_skin = skin_key
        label, caption, caption_text, border, trough, thumb = FRAME_SKINS[skin_key]
        self.frame_skin_btn.configure(text=f"Frame: {label}")

        # Use canvas-drawn scrollbars: Windows native scrollbar rendering can ignore
        # Tk's troughcolor/background options, leaving the bars stuck in system colors.
        for scrollbar in (self.v_scroll, self.h_scroll):
            scrollbar.configure_palette(trough, thumb, caption, border)

        # Windows 11 supports custom DWM caption, text and border colors.
        # Older Windows versions safely retain their native title-bar colors.
        def apply_native_caption():
            try:
                import ctypes
                from ctypes import wintypes
                hwnd = self._get_top_hwnd()
                dwm = ctypes.windll.dwmapi
                dwm.DwmSetWindowAttribute.argtypes = [wintypes.HWND, wintypes.DWORD, ctypes.c_void_p, wintypes.DWORD]
                dwm.DwmSetWindowAttribute.restype = ctypes.c_long
                def colorref(value):
                    value = value.lstrip("#")
                    r, g, b = (int(value[i:i + 2], 16) for i in (0, 2, 4))
                    return wintypes.DWORD(r | (g << 8) | (b << 16))
                for attribute, value in ((35, caption), (36, caption_text), (34, border)):
                    color = colorref(value)
                    dwm.DwmSetWindowAttribute(hwnd, attribute, ctypes.byref(color), ctypes.sizeof(color))
                self.root.update_idletasks()
            except Exception:
                pass
        self.root.after_idle(apply_native_caption)
        if save:
            self._save_settings()

    def _build_frame_skin_menu(self):
        menu = tk.Menu(self.root, tearoff=0)
        for key, values in FRAME_SKINS.items():
            menu.add_command(label=values[0], command=lambda k=key: self._apply_frame_skin(k, save=True))
        menu.add_separator()
        menu.add_command(label="Random frame skin", command=self.random_frame_skin)
        self.frame_skin_menu = menu

    def random_frame_skin(self):
        import random
        choices = [key for key in FRAME_SKINS if key != self.current_frame_skin]
        self._apply_frame_skin(random.choice(choices), save=True)

    def _show_frame_skin_menu(self):
        if getattr(self, "frame_skin_menu", None) is None:
            self._build_frame_skin_menu()
        x = self.frame_skin_btn.winfo_rootx()
        y = self.frame_skin_btn.winfo_rooty() + self.frame_skin_btn.winfo_height()
        try:
            self.frame_skin_menu.tk_popup(x, y)
        finally:
            self.frame_skin_menu.grab_release()

    def _refresh_pin_button_style(self):
        t = self.theme
        if self.always_on_top:
            self.pin_btn.configure(
                text="Pin: ON",
                bg=t["bg_input"],
                fg=t["accent"],
                activebackground=t["bg_input"],
                activeforeground=t["accent"],
            )
        else:
            self.pin_btn.configure(
                text="Pin: OFF",
                bg=t["bg_panel"],
                fg=t["text_fg"],
                activebackground=t["bg_input"],
                activeforeground=t["accent"],
            )

    def _set_win32_topmost(self, state):
        try:
            import ctypes
            hwnd = self._get_top_hwnd()
            HWND_TOPMOST = -1
            HWND_NOTOPMOST = -2
            SWP_NOMOVE = 0x0002
            SWP_NOSIZE = 0x0001
            SWP_NOACTIVATE = 0x0010
            SWP_SHOWWINDOW = 0x0040
            flag = HWND_TOPMOST if state else HWND_NOTOPMOST
            ctypes.windll.user32.SetWindowPos(
                hwnd, flag, 0, 0, 0, 0,
                SWP_NOMOVE | SWP_NOSIZE | SWP_NOACTIVATE | SWP_SHOWWINDOW
            )
        except Exception:
            pass

    def _schedule_topmost_guard(self):
        if self._topmost_guard_job is not None:
            try:
                self.root.after_cancel(self._topmost_guard_job)
            except Exception:
                pass
        self._topmost_guard_job = self.root.after(250, self._topmost_guard_tick)

    def _topmost_guard_tick(self):
        self._topmost_guard_job = None
        try:
            if self.always_on_top and self.root.state() != "iconic":
                import ctypes
                hwnd = self._get_top_hwnd()
                GWL_EXSTYLE = -20
                WS_EX_TOPMOST = 0x00000008
                ex_style = ctypes.windll.user32.GetWindowLongW(hwnd, GWL_EXSTYLE)
                if not (ex_style & WS_EX_TOPMOST):
                    self.root.attributes("-topmost", True)
                    self._set_win32_topmost(True)
        except Exception:
            pass
        self._schedule_topmost_guard()

    def _apply_topmost(self, state, save=True):
        self.always_on_top = bool(state)
        try:
            self.root.attributes("-topmost", self.always_on_top)
        except Exception:
            pass
        self._set_win32_topmost(self.always_on_top)
        self._refresh_pin_button_style()
        if save:
            self._save_settings()

    def toggle_topmost(self):
        self._apply_topmost(not self.always_on_top, save=True)

    def _bind_events(self):
        self.root.bind("<Control-s>", lambda e: (self.save_file(), "break")[1])
        self.root.bind("<Control-o>", lambda e: (self.open_file_dialog(), "break")[1])
        self.root.bind("<Control-r>", lambda e: (self.restore_opened_version(), "break")[1])
        self.root.bind("<Control-f>", lambda e: (self.toggle_search(), "break")[1])
        self.root.bind("<Control-g>", lambda e: (self.toggle_goto(), "break")[1])
        self.root.bind("<Control-t>", lambda e: (self.toggle_topmost(), "break")[1])
        self.root.bind("<Control-a>", self._select_all_protected)
        self.root.bind("<Alt-a>", self._select_all_protected)
        self.root.bind("<Control-c>", self._copy_protected_or_sel)
        self.root.bind("<Escape>", self._on_escape)
        self.root.bind("<F2>", lambda e: (self.toggle_current_line_marker(), "break")[1])
        self.root.bind("<F3>", lambda e: (self.jump_next_marker(), "break")[1])
        self.root.bind("<F5>", lambda e: (self.go_to_line_start(), "break")[1])
        self.root.bind("<FocusOut>", self._on_focus_out)

        self.text.unbind_class("Text", "<Control-e>")
        self.text.unbind_class("Text", "<Control-q>")
        self.text.unbind_class("Text", "<Double-Button-1>")
        self.text.unbind_class("Text", "<Triple-Button-1>")
        self.text.unbind_class("Text", "<B1-Motion>")
        self.text.unbind_class("Text", "<B1-Leave>")
        self.text.unbind_class("Text", "<B1-Enter>")

        self.text.bind("<Control-q>", self._select_word_protected)
        self.text.bind("<Control-Q>", self._select_word_protected)
        self.text.bind("<Control-e>", self._select_function_protected)
        self.text.bind("<Control-E>", self._select_function_protected)
        self.text.bind("<Shift-End>", self._select_to_line_end_protected)
        self.text.bind("<Shift-Home>", self._select_to_line_start_protected)

        self.text.bind("<Control-v>", self._paste_replace_protected)
        self.text.bind("<ButtonPress-1>", self._on_text_mouse_down)
        self.text.bind("<Double-Button-1>", lambda e: "break")
        self.text.bind("<Triple-Button-1>", lambda e: "break")
        self.text.bind("<B1-Motion>", self._on_text_mouse_drag)
        self.text.bind("<ButtonRelease-1>", self._on_text_mouse_up)
        self.text.bind("<KeyPress>", self._on_text_key_press)
        self.text.bind("<KeyRelease>", self._on_text_key_release)
        self.text.bind("<Configure>", lambda e: self._redraw_gutter())
        self.text.bind("<MouseWheel>", lambda e: self.root.after_idle(self._redraw_gutter))

        self.gutter.bind("<Button-1>", self._on_gutter_click)

        self.search_var.trace_add("write", lambda *_: self.update_search_matches())
        self.root.bind("<Control-v>", self._on_root_paste)
        self.root.bind("<Control-V>", self._on_root_paste)
        self.search_entry.bind("<Control-v>", self._on_search_paste)
        self.search_entry.bind("<Control-V>", self._on_search_paste)
        self.search_entry.bind("<<Paste>>", self._on_search_paste)
        self.search_entry.bind("<Return>", self._on_search_return)
        self.search_entry.bind("<Shift-Return>", lambda e: (self.prev_match(), "break")[1])
        self.goto_entry.bind("<Return>", lambda e: (self.execute_goto(), "break")[1])

        self.root.protocol("WM_DELETE_WINDOW", self._on_close)

    def _on_focus_out(self, event):
        self.root.after(5, self._check_focus_lost)

    def _check_focus_lost(self):
        import time
        try:
            if self.root.focus_displayof() is None:
                self._focus_lost_at = time.monotonic()
                self._refocus_pending = True
                self.hide_search(restore_text_focus=False)
                self.hide_goto(restore_text_focus=False)
                if self.protected_range:
                    self._reapply_protected_highlight()
                    self._schedule_strict_hl_guard()
                if self.always_on_top:
                    self.root.attributes("-topmost", True)
                    self._set_win32_topmost(True)
        except Exception:
            self._focus_lost_at = time.monotonic()
            self._refocus_pending = True
            self.hide_search(restore_text_focus=False)
            self.hide_goto(restore_text_focus=False)

    def _reapply_protected_highlight(self):
        if self.protected_range:
            s, e = self.protected_range
            self.text.tag_remove("sel", "1.0", "end")
            self.text.tag_add("protected_hl", s, e)
            self.text.tag_raise("protected_hl")

    def _on_escape(self, event=None):
        had_bar = self.search_bar.winfo_ismapped() or self.goto_bar.winfo_ismapped()
        if had_bar:
            self.hide_search()
            self.hide_goto()
            return "break"
        if self.protected_range:
            self._clear_protected_highlight()
            return "break"

    def _clear_protected_highlight(self):
        self.protected_range = None
        self.text.tag_remove("protected_hl", "1.0", tk.END)
        self.text.tag_remove("sel", "1.0", tk.END)
        self._update_cursor_status()

    def _apply_protected_range(self, start_idx, end_idx):
        if self.text.compare(start_idx, "==", end_idx):
            return
        if self.text.compare(start_idx, ">", end_idx):
            start_idx, end_idx = end_idx, start_idx
        self.protected_range = (start_idx, end_idx)
        self.text.tag_remove("protected_hl", "1.0", tk.END)
        self.text.tag_add("protected_hl", start_idx, end_idx)
        self.text.tag_raise("protected_hl")
        self.text.tag_remove("sel", "1.0", tk.END)
        self._update_cursor_status()

    def _select_all_protected(self, event=None):
        if event and event.widget in (self.search_entry, self.goto_entry):
            return
        self._clear_protected_highlight()
        end_idx = self.text.index("end-1c")
        if end_idx != "1.0":
            self._apply_protected_range("1.0", end_idx)
        return "break"

    def _select_word_protected(self, event=None):
        if event and event.widget in (self.search_entry, self.goto_entry):
            return
        ins = self.text.index("insert")
        line_num, col = map(int, ins.split("."))
        line_text = self.text.get(f"{line_num}.0", f"{line_num}.end")
        if not line_text:
            return "break"

        def is_word_char(ch):
            return ch.isalnum() or ch == "_"

        if col >= len(line_text) and col > 0 and is_word_char(line_text[col - 1]):
            col -= 1
        elif col < len(line_text) and not is_word_char(line_text[col]) and col > 0 and is_word_char(line_text[col - 1]):
            col -= 1

        if col >= len(line_text) or not is_word_char(line_text[col]):
            return "break"

        start_col = col
        while start_col > 0 and is_word_char(line_text[start_col - 1]):
            start_col -= 1

        end_col = col + 1
        while end_col < len(line_text) and is_word_char(line_text[end_col]):
            end_col += 1

        self._apply_protected_range(f"{line_num}.{start_col}", f"{line_num}.{end_col}")
        return "break"

    def _select_function_protected(self, event=None):
        if event and event.widget in (self.search_entry, self.goto_entry):
            return
        ins = self.text.index("insert")
        line_num, col = map(int, ins.split("."))
        line_text = self.text.get(f"{line_num}.0", f"{line_num}.end")
        if not line_text:
            return "break"

        def is_ident_char(ch):
            return ch.isalnum() or ch in ("_", ".", ":")

        search_pos = min(col, len(line_text) - 1) if line_text else 0
        open_paren_col = -1

        depth = 0
        for i in range(search_pos, -1, -1):
            ch = line_text[i]
            if ch == ")" and i < search_pos:
                depth += 1
            elif ch == "(":
                if depth == 0:
                    open_paren_col = i
                    break
                depth -= 1

        if open_paren_col == -1:
            end_word = search_pos
            while end_word < len(line_text) and is_ident_char(line_text[end_word]):
                end_word += 1
            while end_word < len(line_text) and line_text[end_word] == " ":
                end_word += 1
            if end_word < len(line_text) and line_text[end_word] == "(":
                open_paren_col = end_word

        if open_paren_col == -1:
            return self._select_word_protected(event)

        name_end = open_paren_col
        while name_end > 0 and line_text[name_end - 1] == " ":
            name_end -= 1
        name_start = name_end
        while name_start > 0 and is_ident_char(line_text[name_start - 1]):
            name_start -= 1

        if name_start == name_end:
            name_start = open_paren_col

        close_paren_col = -1
        depth = 0
        for j in range(open_paren_col, len(line_text)):
            if line_text[j] == "(":
                depth += 1
            elif line_text[j] == ")":
                depth -= 1
                if depth == 0:
                    close_paren_col = j + 1
                    break

        if close_paren_col == -1:
            close_paren_col = len(line_text)

        self._apply_protected_range(f"{line_num}.{name_start}", f"{line_num}.{close_paren_col}")
        return "break"

    def _select_to_line_end_protected(self, event=None):
        ins = self.text.index("insert")
        line_num = ins.split(".")[0]
        end_idx = f"{line_num}.end"
        if ins != end_idx:
            self._apply_protected_range(ins, end_idx)
        return "break"

    def _select_to_line_start_protected(self, event=None):
        ins = self.text.index("insert")
        line_num = ins.split(".")[0]
        start_idx = f"{line_num}.0"
        if ins != start_idx:
            self._apply_protected_range(start_idx, ins)
        return "break"

    def _is_click_inside_protected_geometry(self, event):
        if not self.protected_range:
            return False
        start, end = self.protected_range
        last_line_info = self.text.dlineinfo("end-1c")
        if last_line_info and event.y > (last_line_info[1] + last_line_info[3]):
            return False

        clicked_idx = self.text.index(f"@{event.x},{event.y}")
        if not (self.text.compare(start, "<=", clicked_idx) and self.text.compare(clicked_idx, "<", end)):
            return False

        end_line = int(end.split(".")[0])
        clicked_line = int(clicked_idx.split(".")[0])
        if clicked_line == end_line:
            last_char_idx = self.text.index(f"{end} - 1c")
            last_bbox = self.text.bbox(last_char_idx)
            if last_bbox is not None and event.x > (last_bbox[0] + last_bbox[2] + 24):
                return False
        return True

    def _stop_drag_scroll(self):
        if self.drag_scroll_job is not None:
            try:
                self.root.after_cancel(self.drag_scroll_job)
            except Exception:
                pass
            self.drag_scroll_job = None

    def _update_drag_selection(self, x, y):
        if not self.drag_anchor:
            return
        cur_idx = self.text.index(f"@{x},{y}")
        self.text.mark_set("insert", cur_idx)
        self.text.tag_remove("sel", "1.0", tk.END)
        self.text.tag_remove("protected_hl", "1.0", tk.END)
        if self.text.compare(self.drag_anchor, "<", cur_idx):
            self.text.tag_add("sel", self.drag_anchor, cur_idx)
        elif self.text.compare(cur_idx, "<", self.drag_anchor):
            self.text.tag_add("sel", cur_idx, self.drag_anchor)

    def _drag_scroll_tick(self):
        self.drag_scroll_job = None
        if not self.is_dragging or not self.drag_anchor:
            return

        w = self.text.winfo_width()
        h = self.text.winfo_height()
        x = self.drag_last_x
        y = self.drag_last_y
        scrolled = False

        if x > w - 10:
            over = max(1, x - (w - 10))
            cols = min(28, 3 + (over // 3) * 2)
            self.text.xview_scroll(cols, "units")
            scrolled = True
        elif x < 10:
            over = max(1, 10 - x)
            cols = min(28, 3 + (over // 3) * 2)
            self.text.xview_scroll(-cols, "units")
            scrolled = True

        if y > h - 10:
            over = max(1, y - (h - 10))
            rows = min(10, 1 + (over // 12))
            self.text.yview_scroll(rows, "units")
            scrolled = True
        elif y < 10:
            over = max(1, 10 - y)
            rows = min(10, 1 + (over // 12))
            self.text.yview_scroll(-rows, "units")
            scrolled = True

        if scrolled:
            clamped_x = max(0, min(w - 1, x))
            clamped_y = max(0, min(h - 1, y))
            self._update_drag_selection(clamped_x, clamped_y)
            self._redraw_gutter()

        self.drag_scroll_job = self.root.after(16, self._drag_scroll_tick)

    def _on_text_mouse_down(self, event):
        had_protected = bool(self.protected_range)
        was_unfocused = self._refocus_pending or (self.root.focus_displayof() is None)
        self.hide_search(restore_text_focus=False)
        self.hide_goto(restore_text_focus=False)
        self._refocus_pending = False
        self._focus_lost_at = 0.0
        self.text.focus_set()
        if self.protected_range and (was_unfocused or self._is_click_inside_protected_geometry(event)):
            start, end = self.protected_range
            self._reapply_protected_highlight()
            self.text.tag_remove("sel", "1.0", "end")
            self.text.tag_add("sel", start, end)
            self.text.mark_set("insert", end)
            self.root.after_idle(self._reapply_protected_highlight)
            return "break"

        # Clicking any visible search result arms that exact occurrence for
        # replacement, even when the query has multiple matches.
        clicked_idx = self.text.index(f"@{event.x},{event.y}")
        for match_start, match_end in self.search_matches:
            if self.text.compare(match_start, "<=", clicked_idx) and self.text.compare(clicked_idx, "<", match_end):
                self._apply_protected_range(match_start, match_end)
                return "break"

        self._clear_protected_highlight()
        self.is_dragging = True
        self.drag_anchor = self.text.index(f"@{event.x},{event.y}")
        self.drag_last_x = event.x
        self.drag_last_y = event.y
        self.text.mark_set("insert", self.drag_anchor)
        self._update_cursor_status()
        return "break"

    def _on_text_mouse_drag(self, event):
        if not self.is_dragging or not self.drag_anchor:
            return "break"
        self.drag_last_x = event.x
        self.drag_last_y = event.y

        w = self.text.winfo_width()
        h = self.text.winfo_height()
        clamped_x = max(0, min(w - 1, event.x))
        clamped_y = max(0, min(h - 1, event.y))
        self._update_drag_selection(clamped_x, clamped_y)

        if event.x > w - 10 or event.x < 10 or event.y > h - 10 or event.y < 10:
            if self.drag_scroll_job is None:
                self.drag_scroll_job = self.root.after(16, self._drag_scroll_tick)
        else:
            self._stop_drag_scroll()
        return "break"

    def _on_text_mouse_up(self, event):
        self._stop_drag_scroll()
        if not self.is_dragging:
            return "break"
        self.is_dragging = False
        self.drag_anchor = None
        try:
            sel_start = self.text.index("sel.first")
            sel_end = self.text.index("sel.last")
            if sel_start != sel_end:
                self._apply_protected_range(sel_start, sel_end)
        except tk.TclError:
            pass
        self._update_cursor_status()
        return "break"

    def _set_win32_clipboard(self, text):


        """Write text directly to Windows global memory so it survives closing the app."""
        try:
            import ctypes

            from ctypes import wintypes

            user32 = ctypes.windll.user32
            kernel32 = ctypes.windll.kernel32

            CF_UNICODETEXT = 13
            GMEM_MOVEABLE = 0x0002

            user32.OpenClipboard.argtypes = [wintypes.HWND]
            user32.OpenClipboard.restype = wintypes.BOOL
            user32.EmptyClipboard.restype = wintypes.BOOL
            user32.SetClipboardData.argtypes = [wintypes.UINT, wintypes.HANDLE]
            user32.SetClipboardData.restype = wintypes.HANDLE
            user32.CloseClipboard.restype = wintypes.BOOL

            kernel32.GlobalAlloc.argtypes = [wintypes.UINT, ctypes.c_size_t]
            kernel32.GlobalAlloc.restype = wintypes.HGLOBAL
            kernel32.GlobalLock.argtypes = [wintypes.HGLOBAL]
            kernel32.GlobalLock.restype = wintypes.LPVOID
            kernel32.GlobalUnlock.argtypes = [wintypes.HGLOBAL]

            win_text = text.replace("\r\n", "\n").replace("\n", "\r\n")
            raw = win_text.encode("utf-16-le") + b"\x00\x00"

            h_mem = kernel32.GlobalAlloc(GMEM_MOVEABLE, len(raw))
            if not h_mem:
                return False
            ptr = kernel32.GlobalLock(h_mem)
            if not ptr:
                return False
            ctypes.memmove(ptr, raw, len(raw))
            kernel32.GlobalUnlock(h_mem)

            if not user32.OpenClipboard(self._get_top_hwnd()):
                return False
            try:
                user32.EmptyClipboard()
                user32.SetClipboardData(CF_UNICODETEXT, h_mem)
            finally:
                user32.CloseClipboard()
            return True
        except Exception:
            return False

    def _copy_protected_or_sel(self, event=None):
        if event and event.widget in (self.search_entry, self.goto_entry):
            return
        txt = ""
        if self.protected_range:
            start, end = self.protected_range
            txt = self.text.get(start, end)
        elif self.text.tag_ranges("sel"):
            txt = self.text.get(tk.SEL_FIRST, tk.SEL_LAST)

        if txt:
            self._last_clipboard = txt
            if not self._set_win32_clipboard(txt):
                self.root.clipboard_clear()
                self.root.clipboard_append(txt)
                self.root.update()
        return "break"

    def _paste_replace_protected(self, event=None):
        if self.protected_range:
            start, end = self.protected_range
            clip = self._get_clipboard_text_safe()
            if not clip:
                return "break"
            line_num = start.split(".")[0]
            prefix = self.text.get(f"{line_num}.0", start)
            if prefix and not prefix.strip():
                first_line = clip.split("\n", 1)[0]
                lead = first_line[:len(first_line) - len(first_line.lstrip(" \t"))]
                if lead.startswith(prefix):
                    clip = clip[len(prefix):]
            self.text.delete(start, end)
            self.text.insert(start, clip)
            self._clear_protected_highlight()
            self._on_content_changed()
            return "break"


    def _on_text_key_press(self, event):
        if event.state & 0x4 or event.state & 0x20000:
            return
        if event.keysym in tuple(f"F{i}" for i in range(1, 25)):
            return
        if self.protected_range:
            if event.keysym in ("Shift_L", "Shift_R", "Control_L", "Control_R", "Alt_L", "Alt_R", "Caps_Lock", "Escape"):
                return
            if event.keysym in ("Up", "Down", "Left", "Right", "Home", "End", "Prior", "Next"):
                self._clear_protected_highlight()
                return
            start, end = self.protected_range
            self.text.delete(start, end)
            self._clear_protected_highlight()
            if event.keysym in ("BackSpace", "Delete"):
                self._on_content_changed()
                return "break"
            if event.keysym == "Return":
                self.text.insert(start, "\n")
                self._on_content_changed()
                return "break"
            if event.keysym == "Tab":
                self.text.insert(start, "    ")
                self._on_content_changed()
                return "break"
            if event.char and event.char.isprintable():
                self.text.insert(start, event.char)
                self._on_content_changed()
                return "break"

    def _on_text_key_release(self, event=None):
        self._on_content_changed()
        self._update_cursor_status()

    def _update_cursor_status(self):
        try:
            ins = self.text.index("insert")
            ln, col = ins.split(".")
            sel_info = ""
            if self.protected_range:
                s, e = self.protected_range
                sel_len = len(self.text.get(s, e))
                sel_info = f" | Selected: {sel_len} chars"
            self.status_right.config(text=f"Ln {ln}, Col {int(col)+1}{sel_info} | UTF-8")
        except Exception:
            pass

    def _on_text_yscroll(self, first, last):
        self.v_scroll.set(first, last)
        self._redraw_gutter()

    def _on_scrollbar_y(self, *args):
        self.text.yview(*args)
        self._redraw_gutter()

    def _redraw_gutter(self):
        t = self.theme
        self.gutter.delete("all")
        total_lines = int(self.text.index("end-1c").split(".")[0])
        current_lines = self.text.get("1.0", "end-1c").split("\n")

        first_visible = int(self.text.index("@0,0").split(".")[0])
        last_visible = int(self.text.index(f"@0,{self.text.winfo_height()}").split(".")[0])

        for line_num in range(first_visible, min(last_visible + 1, total_lines + 1)):
            dline = self.text.dlineinfo(f"{line_num}.0")
            if dline is None:
                continue
            y = dline[1]
            h = dline[3]

            idx = line_num - 1
            is_edited = idx >= len(self.saved_lines) or current_lines[idx] != self.saved_lines[idx]
            if is_edited:
                self.gutter.create_rectangle(0, y + 1, 3, y + h - 1, fill=t["accent"], outline="")

            is_marked = line_num in self.marked_lines
            if is_marked:
                self.gutter.create_oval(7, y + h // 2 - 3, 13, y + h // 2 + 3, fill=t["accent"], outline="")

            fg_color = t["accent"] if is_marked else t["muted_fg"]
            self.gutter.create_text(48, y + h // 2, text=str(line_num), anchor="e", fill=fg_color, font=self.gutter_font)

        self._refresh_marker_tags()

    def _toggle_bear_in_editor(self):
        self.bear_toggle_on = not self.bear_toggle_on
        if self.bear_toggle_on:
            self.bear_toggle_btn.configure(text="Bear: ON")
            self.floating_bear.place(relx=1.0, x=-34, y=10, anchor="ne")
            self.floating_bear.lift()
        else:
            self.bear_toggle_btn.configure(text="Bear: OFF")
            self.floating_bear.place_forget()
        self._save_settings()

    def _focus_editor_only(self, event=None):
        self._focus_lost_at = 0.0
        self._refocus_pending = False
        self.hide_search(restore_text_focus=False)
        self.hide_goto(restore_text_focus=False)
        self.text.focus_set()
        if self.protected_range:
            self._refocus_pending = True
            self._reapply_protected_highlight()
            self._schedule_strict_hl_guard()
            self.root.after_idle(self._reapply_protected_highlight)
            self._schedule_strict_hl_guard()
        return "break"

    def _on_gutter_click(self, event):
        clicked_line = int(self.text.index(f"@0,{event.y}").split(".")[0])
        if clicked_line in self.marked_lines:
            self.marked_lines.remove(clicked_line)
        else:
            self.marked_lines.add(clicked_line)
        self._redraw_gutter()

    def toggle_current_line_marker(self):
        cur_line = int(self.text.index("insert").split(".")[0])
        if cur_line in self.marked_lines:
            self.marked_lines.remove(cur_line)
        else:
            self.marked_lines.add(cur_line)
        self._redraw_gutter()

    def go_to_line_start(self):
        """F5: put the cursor at the very start of the line last clicked on or highlighted."""
        if self.protected_range:
            idx = self.protected_range[0]
        else:
            idx = self.text.index("insert")
        line = idx.split(".")[0]
        self._clear_protected_highlight()
        target = f"{line}.0"
        self.text.mark_set("insert", target)
        self.text.see(target)
        self._redraw_gutter()
        self._update_cursor_status()

    def jump_next_marker(self):
        if not self.marked_lines:
            return
        cur_line = int(self.text.index("insert").split(".")[0])
        sorted_marks = sorted(self.marked_lines)
        next_marks = [m for m in sorted_marks if m > cur_line]
        target = next_marks[0] if next_marks else sorted_marks[0]
        self.jump_to_line(target)

    def _refresh_marker_tags(self):
        self.text.tag_remove("marked_line", "1.0", tk.END)
        total_lines = int(self.text.index("end-1c").split(".")[0])
        valid_marks = set()
        for ln in self.marked_lines:
            if 1 <= ln <= total_lines:
                valid_marks.add(ln)
                self.text.tag_add("marked_line", f"{ln}.0", f"{ln}.end+1c")
        self.marked_lines = valid_marks
        self.text.tag_lower("marked_line")

    def _on_root_paste(self, event=None):

        # If the search bar is open and focus hasn't settled on self.text, route Ctrl+V straight to search.
        if self.search_bar.winfo_ismapped() and event.widget is not self.text:
            self.search_entry.focus_force()
            return self._on_search_paste(event)

    def _get_clipboard_text_safe(self):
        import time
        for _ in range(5):
            try:
                clip = self.root.clipboard_get()
                if clip:
                    self._last_clipboard = clip
                    return clip
            except tk.TclError:
                time.sleep(0.015)
        return self._last_clipboard

    def _on_search_paste(self, event=None):
        clip = self._get_clipboard_text_safe()
        if not clip:
            return "break"

        clip = clip.replace("\r\n", "\n")

        if self.search_entry.selection_present():
            sel_first = self.search_entry.index(tk.SEL_FIRST)
            sel_last = self.search_entry.index(tk.SEL_LAST)
            current = self.search_var.get()
            ins = sel_first
            new_query = current[:sel_first] + clip + current[sel_last:]
        else:
            ins = self.search_entry.index(tk.INSERT)
            current = self.search_var.get()
            new_query = current[:ins] + clip + current[ins:]

        self.search_var.set(new_query)
        self.search_entry.icursor(ins + len(clip))
        self.root.after_idle(self._finish_unique_search_paste)
        return "break"

    def _finish_unique_search_paste(self):
        if not self.search_bar.winfo_ismapped():
            return
        if len(self.search_matches) == 1:
            self._activate_unique_search_result()

    def _on_search_return(self, event=None):
        if len(self.search_matches) == 1:
            self._activate_unique_search_result()
        else:
            self.next_match()
        return "break"

    def _activate_unique_search_result(self):
        """Turn the only search hit into a persistent protected highlight."""
        if len(self.search_matches) != 1:
            return
        start, end = self.search_matches[0]
        self._clear_protected_highlight()
        self.hide_search(restore_text_focus=False)
        # Search is finished; discard its offsets so clicks are handled as normal edits.
        self.search_matches = []
        self.current_match_idx = -1
        self.text.focus_set()
        self._apply_protected_range(start, end)
        self.text.mark_set("insert", end)
        self.text.see(start)
        self._update_cursor_status()
        self._redraw_gutter()


    def toggle_search(self):
        if self.search_bar.winfo_ismapped():
            self.hide_search()
        else:
            self.hide_goto(restore_text_focus=False)
            self.search_bar.pack(side=tk.TOP, fill=tk.X, after=self.top_bar)
            self.search_border.pack(side=tk.TOP, fill=tk.X, after=self.search_bar)
            self.search_bar.update_idletasks()
            self.search_entry.focus_force()
            self.search_entry.select_range(0, tk.END)
            self.update_search_matches()

    def hide_search(self, restore_text_focus=True):
        if self.search_bar.winfo_ismapped():
            self.search_bar.pack_forget()
            self.search_border.pack_forget()
            self.text.tag_remove("search_hit", "1.0", tk.END)
            self.text.tag_remove("search_active", "1.0", tk.END)
            if restore_text_focus:
                self.text.focus_set()

    def update_search_matches(self):
        t = self.theme
        # A previous one-result search may have left an editable protected range.
        # Clear it before recalculating so changing the query cannot leave stale text selected.
        if self.protected_range:
            self._clear_protected_highlight()
        self.text.tag_remove("search_hit", "1.0", tk.END)
        self.text.tag_remove("search_active", "1.0", tk.END)
        for widget in self.search_pills_frame.winfo_children():
            widget.destroy()

        self.search_matches = []
        self.current_match_idx = -1
        query = self.search_var.get()
        if not query:
            self.search_count_lbl.config(text="0 matches")
            return

        start_pos = "1.0"
        seen_rows = []
        while True:
            pos = self.text.search(query, start_pos, stopindex=tk.END, nocase=True)
            if not pos:
                break
            end_pos = f"{pos}+{len(query)}c"
            self.text.tag_add("search_hit", pos, end_pos)
            self.search_matches.append((pos, end_pos))
            row_num = int(pos.split(".")[0])
            if row_num not in seen_rows:
                seen_rows.append(row_num)
            start_pos = end_pos

        count = len(self.search_matches)
        self.search_count_lbl.config(text=f"{count} match" if count == 1 else f"{count} matches")

        for r in seen_rows[:14]:
            pill = tk.Button(
                self.search_pills_frame,
                text=f"L{r}",
                bg=t["bg_input"],
                fg=t["accent"],
                activebackground=t["accent"],
                activeforeground=t["pill_active_fg"],
                bd=0,
                padx=5,
                pady=1,
                font=("Segoe UI", 8, "bold"),
                cursor="hand2",
                command=lambda line=r: self.jump_to_line(line),
            )
            pill.pack(side=tk.LEFT, padx=2)

        if self.search_matches:
            self.current_match_idx = 0
            self._highlight_active_match()
            # Keep the query field usable while the user is typing. A unique hit is
            # committed to the document on Ctrl+V (after paste) or Enter, where it
            # becomes a normal Tk text selection rather than a protected range.

    def _highlight_active_match(self):
        self.text.tag_remove("search_active", "1.0", tk.END)
        if 0 <= self.current_match_idx < len(self.search_matches):
            pos, end_pos = self.search_matches[self.current_match_idx]
            self.text.tag_add("search_active", pos, end_pos)
            self.text.tag_raise("search_active")
            self.text.see(pos)
            self._redraw_gutter()

    def next_match(self):
        if not self.search_matches:
            return
        self.current_match_idx = (self.current_match_idx + 1) % len(self.search_matches)
        self._highlight_active_match()

    def prev_match(self):
        if not self.search_matches:
            return
        self.current_match_idx = (self.current_match_idx - 1) % len(self.search_matches)
        self._highlight_active_match()

    def toggle_goto(self):
        if self.goto_bar.winfo_ismapped():
            self.hide_goto()
        else:
            self.hide_search(restore_text_focus=False)
            self.goto_bar.pack(side=tk.TOP, fill=tk.X, after=self.top_bar)
            self.goto_border.pack(side=tk.TOP, fill=tk.X, after=self.goto_bar)
            self.goto_entry.focus_set()
            self.goto_entry.select_range(0, tk.END)

    def hide_goto(self, restore_text_focus=True):
        if self.goto_bar.winfo_ismapped():
            self.goto_bar.pack_forget()
            self.goto_border.pack_forget()
            if restore_text_focus:
                self.text.focus_set()

    def execute_goto(self):
        raw = self.goto_var.get().strip()
        if raw.isdigit():
            self.jump_to_line(int(raw))
            self.hide_goto()

    def jump_to_line(self, line_num):
        total_lines = int(self.text.index("end-1c").split(".")[0])
        target = max(1, min(line_num, total_lines))
        idx = f"{target}.0"
        self.text.mark_set("insert", idx)
        self.text.see(idx)
        self._redraw_gutter()
        self._update_cursor_status()

    def _set_saved_snapshot(self):
        self.saved_lines = self.text.get("1.0", "end-1c").split("\n")

    def _has_unsaved_changes(self):
        current_lines = self.text.get("1.0", "end-1c").split("\n")
        return current_lines != self.saved_lines

    def _on_content_changed(self):
        self._update_title()
        self._redraw_gutter()

    def _update_title(self):
        name = os.path.basename(self.current_file) if self.current_file else "Untitled"
        dirty = "*" if self._has_unsaved_changes() else ""
        self.root.title(f"{dirty}{name} - AmelieNotepad")
        self.status_left.config(text=f"AmelieNotepad v20  •  {dirty}{name}")


    def _create_backup(self, tag="auto"):
        if not self.current_file or not os.path.isfile(self.current_file):
            return
        try:
            base = os.path.basename(self.current_file)
            stamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
            bak_name = f"{base}.{stamp}_{tag}.bak"
            bak_path = os.path.join(self.backup_dir, bak_name)
            with open(self.current_file, "r", encoding="utf-8", errors="replace") as src:
                data = src.read()
            with open(bak_path, "w", encoding="utf-8") as dst:
                dst.write(data)
            all_baks = sorted(glob.glob(os.path.join(self.backup_dir, "*.bak")), key=os.path.getmtime)
            for old_bak in all_baks[:-40]:
                try:
                    os.remove(old_bak)
                except Exception:
                    pass
        except Exception:
            pass

    def open_file_dialog(self):
        path = filedialog.askopenfilename(
            title="Open File",
            filetypes=[("All Files", "*.*"), ("Lua & Text Files", "*.lua *.toc *.txt *.xml")],
        )
        if path:
            self.load_file(path)

    def save_as_file(self):
        initial_name = os.path.basename(self.current_file) if self.current_file else ""
        initial_dir = os.path.dirname(self.current_file) if self.current_file else self.app_dir
        path = filedialog.asksaveasfilename(
            title="Save As",
            initialdir=initial_dir,
            initialfile=initial_name,
            filetypes=[("All Files", "*.*"), ("Lua Files", "*.lua"), ("Text Files", "*.txt")],
        )
        if not path:
            return
        self.current_file = os.path.abspath(path)
        self.save_file(silent=False)

    def load_file(self, filepath, skip_switch_save=False):
        if not skip_switch_save and self.current_file and self._has_unsaved_changes():
            self._create_backup("preswitch")
            self.save_file(silent=True)

        try:
            with open(filepath, "r", encoding="utf-8", errors="replace") as f:
                content = f.read()
        except Exception as exc:
            messagebox.showerror("Open Error", f"Could not open file:\n{exc}")
            return

        self.current_file = os.path.abspath(filepath)
        self._create_backup("onopen")

        self.marked_lines.clear()
        self._clear_protected_highlight()
        self.hide_search()
        self.hide_goto()

        self.text.delete("1.0", tk.END)
        self.text.insert("1.0", content)
        self.opened_text = self.text.get("1.0", "end-1c")
        self.text.edit_reset()
        self._set_saved_snapshot()
        self._update_title()
        self.text.mark_set("insert", "1.0")
        self.text.see("1.0")
        self._redraw_gutter()
        self._update_cursor_status()

    def restore_opened_version(self):
        """Put the file back exactly as it was when it was opened (Ctrl+Z undoes this)."""
        if self.opened_text is None:
            messagebox.showinfo("Restore", "Nothing to restore yet. Open a file first.", parent=self.root)
            return
        if self.text.get("1.0", "end-1c") == self.opened_text:
            return
        if not messagebox.askyesno(
            "Restore opened version",
            "Replace everything with the version from when you opened this file?\n\n"
            "Your edits since then will be replaced (Ctrl+Z brings them back).",
            parent=self.root,
        ):
            return
        self._clear_protected_highlight()
        self.text.edit_separator()
        self.text.delete("1.0", tk.END)
        self.text.insert("1.0", self.opened_text)
        self.text.edit_separator()
        self.marked_lines.clear()
        self.text.mark_set("insert", "1.0")
        self.text.see("1.0")
        self._on_content_changed()
        self._update_cursor_status()
        self.text.focus_set()

    def save_file(self, silent=False):
        if not self.current_file:
            path = filedialog.asksaveasfilename(
                title="Save File",
                defaultextension=".lua",
                filetypes=[("Lua Files", "*.lua"), ("Text Files", "*.txt"), ("All Files", "*.*")],
            )
            if not path:
                return
            self.current_file = os.path.abspath(path)

        self._create_backup("presave")
        try:
            content = self.text.get("1.0", "end-1c")
            with open(self.current_file, "w", encoding="utf-8") as f:
                f.write(content)
            self._set_saved_snapshot()
            self._update_title()
            self._redraw_gutter()
            if not silent:
                t = self.theme
                self.top_hint.config(text="Saved & backed up ✓", fg=t["status_ok_fg"])
                self.root.after(2200, lambda: self.top_hint.config(
                    text="Ready | Ctrl+Q: Word | Ctrl+E: Function | Ctrl+T: Pin",
                    fg=self.theme["muted_fg"]
                ))
        except Exception as exc:
            if not silent:
                messagebox.showerror("Save Error", f"Could not save file:\n{exc}")

    def _on_close(self):
        # Remember the last window size and position. Keep the last normal
        # geometry when closing while maximized, and remember maximized state.
        try:
            state = self.root.state()
            self.settings["window_state"] = "zoomed" if state == "zoomed" else "normal"
            if state == "normal":
                self.root.update_idletasks()
                geometry = self.root.geometry()
                if geometry and "x" in geometry:
                    self.settings["window_geometry"] = geometry
            self._save_settings()
        except Exception:
            pass
        self._stop_drag_scroll()
        if self._topmost_guard_job is not None:
            try:
                self.root.after_cancel(self._topmost_guard_job)
            except Exception:
                pass
        if self.current_file and self._has_unsaved_changes():
            self._create_backup("presave")
            self.save_file(silent=True)
        self.root.destroy()

    def _start_ipc_server(self):
        def server_loop():
            try:
                srv = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
                srv.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
                srv.bind(("127.0.0.1", APP_PORT))
                srv.listen(5)
                while True:
                    conn, _ = srv.accept()
                    data = conn.recv(4096).decode("utf-8", errors="ignore").strip()
                    conn.close()
                    if data:
                        self.root.after(0, lambda p=data: self._handle_ipc_message(p))
            except Exception:
                pass

        t = threading.Thread(target=server_loop, daemon=True)
        t.start()

    def _bring_to_front(self):
        """Restore from minimized and take keyboard focus, even from the background."""
        try:
            if self.root.state() == "iconic":
                self.root.deiconify()
        except Exception:
            pass
        try:
            import ctypes
            user32 = ctypes.windll.user32
            kernel32 = ctypes.windll.kernel32
            hwnd = self._get_top_hwnd()
            SW_RESTORE = 9
            if user32.IsIconic(hwnd):
                user32.ShowWindow(hwnd, SW_RESTORE)
            fg = user32.GetForegroundWindow()
            fg_thread = user32.GetWindowThreadProcessId(fg, None) if fg else 0
            my_thread = kernel32.GetCurrentThreadId()
            attached = False
            if fg_thread and fg_thread != my_thread:
                attached = bool(user32.AttachThreadInput(my_thread, fg_thread, True))
            user32.SetForegroundWindow(hwnd)
            user32.BringWindowToTop(hwnd)
            if attached:
                user32.AttachThreadInput(my_thread, fg_thread, False)
        except Exception:
            pass
        self.root.lift()
        self.root.focus_force()
        if self.always_on_top:
            self._set_win32_topmost(True)

    def _handle_ipc_message(self, payload):
        self._bring_to_front()
        if payload != "__FOCUS__" and os.path.isfile(payload):
            self.load_file(payload)


def main():
    try:
        import ctypes
        ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID("Amelie.AmelieNotepad.17")
    except Exception:
        pass

    target_file = os.path.abspath(sys.argv[1]) if len(sys.argv) > 1 and os.path.isfile(sys.argv[1]) else None
    if forward_to_existing_instance(target_file):
        return

    root = tk.Tk()
    AmelieNotepad(root, initial_file=target_file)
    root.mainloop()


if __name__ == "__main__":
    main()
