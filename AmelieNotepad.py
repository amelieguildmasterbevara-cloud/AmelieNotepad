import os
import re
import sys
import json
import glob
import socket
import threading
import datetime
import time
import random
import tkinter as tk
from tkinter import filedialog, messagebox

APP_PORT = 47891
DEFAULT_SKIN = "neon_violet_grid"
OPACITY_STEPS = (0.60, 0.72, 0.82, 0.90, 1.0)

SKINS = {
    "neon_violet_grid": {
        "label": "Neon Violet",
        "alpha": 0.80,
        "bg_main": "#0d0917",
        "bg_panel": "#161026",
        "bg_input": "#22183a",
        "border": "#c04dff",
        "gutter_bg": "#120c20",
        "gutter_divider": "#2c1d4d",
        "accent": "#e879f9",
        "text_fg": "#f5ebff",
        "muted_fg": "#9479b8",
        "highlight_bg": "#c04dff",
        "highlight_fg": "#12061c",
        "marker_row_bg": "#26143d",
        "search_hit_bg": "#3b1d5e",
        "search_hit_fg": "#fae8ff",
        "search_active_bg": "#38e8ff",
        "search_active_fg": "#07131c",
        "pill_active_fg": "#12061c",
        "status_ok_fg": "#38e8ff",
        "scroll_trough": "#120c20",
        "scroll_thumb": "#5c2d82",
        "scroll_active": "#e879f9",
        "title_fg": "#f5ebff",
        "editor_font": ("Consolas", 12),
        "gutter_font": ("Consolas", 11),
        "ui_font": ("Segoe UI", 9, "bold"),
        "ui_font_bold": ("Segoe UI", 9, "bold"),
        "line_spacing": 3,
        "frame_thickness": 2,
    },
    "death_veil": {
        "label": "Death",
        "alpha": 0.86,
        "bg_main": "#050506",
        "bg_panel": "#0c0c0e",
        "bg_input": "#16161a",
        "border": "#3c3c44",
        "gutter_bg": "#08080a",
        "gutter_divider": "#1e1e24",
        "accent": "#8e8e99",
        "text_fg": "#d4d4d8",
        "muted_fg": "#63636e",
        "highlight_bg": "#52525b",
        "highlight_fg": "#fafafa",
        "marker_row_bg": "#17171b",
        "search_hit_bg": "#232329",
        "search_hit_fg": "#e4e4e8",
        "search_active_bg": "#a1a1aa",
        "search_active_fg": "#09090b",
        "pill_active_fg": "#09090b",
        "status_ok_fg": "#9ca3af",
        "scroll_trough": "#08080a",
        "scroll_thumb": "#2c2c33",
        "scroll_active": "#8e8e99",
        "title_fg": "#d4d4d8",
        "editor_font": ("Cascadia Mono", 11),
        "gutter_font": ("Cascadia Mono", 10),
        "ui_font": ("Segoe UI", 9),
        "ui_font_bold": ("Segoe UI", 9, "bold"),
        "line_spacing": 2,
        "frame_thickness": 2,
    },
    "glass_veil": {
        "label": "Glass Veil",
        "alpha": 1.0,
        "bg_main": "#0b0c10",
        "bg_panel": "#12141b",
        "bg_input": "#1a1d27",
        "border": "#52586b",
        "gutter_bg": "#0e1016",
        "gutter_divider": "#252936",
        "accent": "#c4b5fd",
        "text_fg": "#e2d9ff",
        "muted_fg": "#767d94",
        "highlight_bg": "#6d5dfc",
        "highlight_fg": "#f8f7ff",
        "marker_row_bg": "#1b1e2b",
        "search_hit_bg": "#2a2e40",
        "search_hit_fg": "#ede9fe",
        "search_active_bg": "#a78bfa",
        "search_active_fg": "#0c0d12",
        "pill_active_fg": "#0c0d12",
        "status_ok_fg": "#b8c0d8",
        "scroll_trough": "#0e1016",
        "scroll_thumb": "#363b4d",
        "scroll_active": "#c4b5fd",
        "title_fg": "#e5e7f0",
        "editor_font": ("Cascadia Mono", 12),
        "gutter_font": ("Cascadia Mono", 11),
        "ui_font": ("Segoe UI", 9),
        "ui_font_bold": ("Segoe UI", 9, "bold"),
        "line_spacing": 2,
        "frame_thickness": 1,
    },
    "prism_grid": {
        "label": "Prism Grid",
        "alpha": 0.64,
        "bg_main": "#0b0c10",
        "bg_panel": "#12141b",
        "bg_input": "#1a1d27",
        "border": "#00ff41",
        "gutter_bg": "#0e1016",
        "gutter_divider": "#3b2363",
        "accent": "#e879f9",
        "text_fg": "#e6f3ff",
        "muted_fg": "#7c94b8",
        "highlight_bg": "#facc15",
        "highlight_fg": "#090b0f",
        "marker_row_bg": "#21163d",
        "search_hit_bg": "#ff3b8d",
        "search_hit_fg": "#fff5fa",
        "search_active_bg": "#38e8ff",
        "search_active_fg": "#06101a",
        "pill_active_fg": "#090b0f",
        "status_ok_fg": "#38e8ff",
        "scroll_trough": "#0e1016",
        "scroll_thumb": "#6b32a8",
        "scroll_active": "#e879f9",
        "title_fg": "#7cf4ff",
        "editor_font": ("Cascadia Mono", 12),
        "gutter_font": ("Cascadia Mono", 11),
        "ui_font": ("Segoe UI", 9, "bold"),
        "ui_font_bold": ("Segoe UI", 9, "bold"),
        "line_spacing": 2,
        "frame_thickness": 2,
    },
    "windows_cmd": {
        "label": "CMD Prompt",
        "alpha": 0.90,
        "bg_main": "#0c0c0c",
        "bg_panel": "#161616",
        "bg_input": "#242424",
        "border": "#767676",
        "gutter_bg": "#0a0a0a",
        "gutter_divider": "#2c2c2c",
        "accent": "#cccccc",
        "text_fg": "#cccccc",
        "muted_fg": "#767676",
        "highlight_bg": "#cccccc",
        "highlight_fg": "#0c0c0c",
        "marker_row_bg": "#1f1f1f",
        "search_hit_bg": "#333333",
        "search_hit_fg": "#f2f2f2",
        "search_active_bg": "#f9f1a5",
        "search_active_fg": "#0c0c0c",
        "pill_active_fg": "#0c0c0c",
        "status_ok_fg": "#16c60c",
        "scroll_trough": "#0a0a0a",
        "scroll_thumb": "#4a4a4a",
        "scroll_active": "#cccccc",
        "title_fg": "#f2f2f2",
        "editor_font": ("Consolas", 11),
        "gutter_font": ("Consolas", 10),
        "ui_font": ("Consolas", 9),
        "ui_font_bold": ("Consolas", 9, "bold"),
        "line_spacing": 0,
        "frame_thickness": 1,
    },
    "neon_violet_beacon": {
        "label": "Neon Violet Beacon",
        "alpha": 0.80,
        "bg_main": "#0d0917",
        "bg_panel": "#161026",
        "bg_input": "#22183a",
        "border": "#c04dff",
        "gutter_bg": "#120c20",
        "gutter_divider": "#2c1d4d",
        "accent": "#e879f9",
        "text_fg": "#f5ebff",
        "muted_fg": "#9479b8",
        "highlight_bg": "#facc15",
        "highlight_fg": "#090b0f",
        "marker_row_bg": "#26143d",
        "search_hit_bg": "#3b1d5e",
        "search_hit_fg": "#fae8ff",
        "search_active_bg": "#38e8ff",
        "search_active_fg": "#07131c",
        "pill_active_fg": "#090b0f",
        "status_ok_fg": "#38e8ff",
        "scroll_trough": "#120c20",
        "scroll_thumb": "#5c2d82",
        "scroll_active": "#e879f9",
        "title_fg": "#f5ebff",
        "editor_font": ("Consolas", 12),
        "gutter_font": ("Consolas", 11),
        "ui_font": ("Segoe UI", 9, "bold"),
        "ui_font_bold": ("Segoe UI", 9, "bold"),
        "line_spacing": 3,
        "frame_thickness": 2,
    },
    "aura_theme": {
        "label": "Aura Theme",
        "alpha": 0.84,
        "bg_main": "#15141b",
        "bg_panel": "#211d26",
        "bg_input": "#110f18",
        "border": "#a277ff",
        "gutter_bg": "#15141b",
        "gutter_divider": "#2d2b38",
        "accent": "#61ffca",
        "text_fg": "#edecee",
        "muted_fg": "#8a849e",
        "highlight_bg": "#a277ff",
        "highlight_fg": "#15141b",
        "marker_row_bg": "#2d2b38",
        "search_hit_bg": "#3d375e",
        "search_hit_fg": "#edecee",
        "search_active_bg": "#61ffca",
        "search_active_fg": "#15141b",
        "pill_active_fg": "#15141b",
        "status_ok_fg": "#61ffca",
        "scroll_trough": "#15141b",
        "scroll_thumb": "#2d2b38",
        "scroll_active": "#61ffca",
        "title_fg": "#edecee",
        "editor_font": ("Cascadia Mono", 12),
        "gutter_font": ("Cascadia Mono", 11),
        "ui_font": ("Segoe UI", 9, "bold"),
        "ui_font_bold": ("Segoe UI", 9, "bold"),
        "line_spacing": 2,
        "frame_thickness": 2,

    },
}

SKIN_ORDER = list(SKINS.keys())

THEME_TAB_PALETTES = {
    # Exclusive violet active tabs for Neon Violet skins only
    "neon_violet_grid": {
        "active_bg": "#6d28d9",
        "active_fg": "#f5f3ff",
        "active_border": "#d8b4fe",
        "dim_bg": "#24183b",
        "dim_fg": "#8b78ad",
    },
    "neon_violet_beacon": {
        "active_bg": "#7e22ce",
        "active_fg": "#faf5ff",
        "active_border": "#facc15",
        "dim_bg": "#25173d",
        "dim_fg": "#9480b8",
    },
    # Distinct palettes for the other themes (no violet active tabs)
    "aura_theme": {
        "active_bg": "#0f766e",
        "active_fg": "#ecfdf5",
        "active_border": "#61ffca",
        "dim_bg": "#1b2428",
        "dim_fg": "#7e969c",
    },
    "prism_grid": {
        "active_bg": "#15803d",
        "active_fg": "#f0fdf4",
        "active_border": "#00ff41",
        "dim_bg": "#14221b",
        "dim_fg": "#779c86",
    },
    "glass_veil": {
        "active_bg": "#1d4ed8",
        "active_fg": "#eff6ff",
        "active_border": "#93c5fd",
        "dim_bg": "#161e2e",
        "dim_fg": "#7c8fae",
    },
    "death_veil": {
        "active_bg": "#3f3f46",
        "active_fg": "#fafafa",
        "active_border": "#a1a1aa",
        "dim_bg": "#141417",
        "dim_fg": "#6b6b75",
    },
    "windows_cmd": {
        "active_bg": "#262626",
        "active_fg": "#f5f5f5",
        "active_border": "#a3a3a3",
        "dim_bg": "#121212",
        "dim_fg": "#6e6e6e",
    },
}

UNIVERSAL_SEARCH_MISMATCH = {
    "bright_red_violet": {"background": "#ff006e", "foreground": "#ffffff"},
    "frog_green_dim": {"background": "#37a84a", "foreground": "#09170b"},
}




def get_app_dir():
    if getattr(sys, "frozen", False):
        return os.path.dirname(os.path.abspath(sys.executable))
    return os.path.dirname(os.path.abspath(__file__))


try:
    from PIL import Image, ImageTk
    HAS_PIL = True
except ImportError:
    Image = None
    ImageTk = None
    HAS_PIL = False

def get_resource_dir():
    if getattr(sys, "frozen", False) and hasattr(sys, "_MEIPASS"):
        return sys._MEIPASS
    return os.path.dirname(os.path.abspath(__file__))



def forward_to_existing_instance(filepath):
    try:
        import ctypes
        ctypes.windll.user32.AllowSetForegroundWindow(0xFFFFFFFF)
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
    """Canvas-drawn scrollbar driven entirely by the active skin."""
    def __init__(self, master, orient, command=None, **kwargs):
        self.orient = orient
        self.command = command
        self.first = 0.0
        self.last = 1.0
        self.trough_color = "#0e1522"
        self.thumb_color = "#24546b"
        self.active_color = "#38e8ff"
        self.border_color = "#2ad4eb"
        self._drag_offset = None
        size = 14
        super().__init__(
            master,
            width=size if orient == tk.VERTICAL else 1,
            height=size if orient == tk.HORIZONTAL else 1,
            bg=self.trough_color,
            bd=0,
            highlightthickness=0,
            relief=tk.FLAT,
            **kwargs,
        )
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
        fill = self.active_color if self._hover else self.thumb_color
        if self.orient == tk.VERTICAL:
            self.create_rectangle(pad, start + 1, max(pad + 1, cross - pad), end - 1,
                                  fill=fill, outline=self.border_color, width=1)
        else:
            self.create_rectangle(start + 1, pad, end - 1, max(pad + 1, cross - pad),
                                  fill=fill, outline=self.border_color, width=1)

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
    CORE_COLORS = {
        "cube1": ("#e6d3b3", "#12061c"),  # beige / dark plum
        "cube2": ("#38e8ff", "#07131c"),  # cyan / dark navy
    }

    @classmethod
    def _core_for_path(cls, _path, fallback_cube="cube1"):
        return fallback_cube if fallback_cube in cls.CORE_COLORS else "cube1"

    def _active_core_key(self):
        fallback = getattr(self, "_active_cube", "cube1")
        if 0 <= getattr(self, "active_tab_idx", -1) < len(getattr(self, "doc_tabs", [])):
            tab = self.doc_tabs[self.active_tab_idx]
            cube = tab.get("cube") or fallback
            return cube if cube in self.CORE_COLORS else "cube1"
        return fallback if fallback in self.CORE_COLORS else "cube1"

    def _apply_core_theme_colors(self):
        s = self.skin
        core_key = self._active_core_key()
        lit_hex, dim_hex = self.CORE_COLORS.get(core_key, (s["highlight_bg"], s["highlight_fg"]))

        prot_bg = lit_hex if core_key == "cube2" else s["highlight_bg"]
        prot_fg = dim_hex if core_key == "cube2" else s["highlight_fg"]
        self.text.tag_configure("protected_hl", background=prot_bg, foreground=prot_fg)
        self.text.tag_configure("protected_hl_blur", background=prot_bg, foreground=prot_fg)
        active_bg, active_fg = (s["search_active_bg"], s["search_active_fg"]) if core_key == "cube1" else (lit_hex, dim_hex)
        self.text.tag_configure("search_active", background=active_bg, foreground=active_fg)
        self.text.tag_configure("search_hit", background=s["search_hit_bg"], foreground=s["search_hit_fg"])
        self._refresh_cube_indicator_styles()

    def __init__(self, root, initial_file=None):
        self.root = root
        self.app_dir = get_app_dir()
        self.res_dir = get_resource_dir()
        self.backup_dir = os.path.join(self.app_dir, "Backups")
        self.settings_path = os.path.join(self.app_dir, "AmelieNotepad_settings.json")
        os.makedirs(self.backup_dir, exist_ok=True)

        self.settings = self._load_settings()
        self.current_skin_key = self.settings.get("skin", DEFAULT_SKIN)
        if self.current_skin_key not in SKINS:
            self.current_skin_key = DEFAULT_SKIN
        default_alpha = SKINS[self.current_skin_key].get("alpha", 0.85)
        if self.current_skin_key == "glass_veil":
            self.opacity = default_alpha
        else:
            try:
                self.opacity = max(0.25, min(1.0, float(self.settings.get("opacity", default_alpha))))
            except (TypeError, ValueError):
                self.opacity = default_alpha
        self.always_on_top = bool(self.settings.get("always_on_top", True))
        self.bear_toggle_on = bool(self.settings.get("bear_toggle_on", False))
        self.bear_img_mode = "bear_gif"
        self.locked_files = {
            self._lock_key(p)
            for p in self.settings.get("locked_files", [])
            if isinstance(p, str) and p and not self._is_ephemeral_bundle_path(p)
        }
        raw_markers = self.settings.get("locked_markers", {})
        self.locked_markers = {}
        if isinstance(raw_markers, dict):
            for p, lines in raw_markers.items():
                if isinstance(p, str) and p and not self._is_ephemeral_bundle_path(p) and isinstance(lines, list):
                    valid_lines = sorted({int(n) for n in lines if isinstance(n, int) and n >= 1})
                    if valid_lines:
                        self.locked_markers[self._lock_key(p)] = valid_lines
        self._untitled_locked = False
        self.file_locked = False
        self._bear_gif_frames = []
        self._bear_gif_delays = []
        self._bear_gif_index = 0
        self._bear_gif_job = None
        self._tray_icon = None
        self._tray_thread = None

        self.current_file = None
        self.saved_lines = []
        self.marked_lines = set()
        self.marker_anchor = None
        self.protected_range = None
        self.is_dragging = False
        self.drag_anchor = None
        self.drag_last_x = 0
        self.drag_last_y = 0
        self.drag_scroll_job = None
        self.search_matches = []
        self.current_match_idx = -1
        self._last_search_match = None
        self._last_clipboard = ""
        self._undo_checkpoints = []
        self._last_output_undo = None
        self._topmost_guard_job = None
        self._focus_lost_at = 0.0
        self._refocus_pending = False
        self.opened_text = None
        self._saved_search_query = ""
        self._saved_search_idx = -1
        self._wndproc_ref = None
        self._prev_wndproc = None

        self._win_drag_origin = None
        self._resize_origin = None
        self._md_viewer_win = None
        self._last_click_return = None
        self._bear_return_target = None
        self._bear_breadcrumb_pos = None
        self._bear_breadcrumb_job = None
        self._bear_breadcrumb_phase = False
        self._cube_state = "idle"
        self._tab_highlight_on = True
        self._cube_slots = {
            "cube1": {"tabs": [], "tab_entries": [], "active": None, "protected": None, "yview": 0.0, "insert": "1.0", "spawned": True},
            "cube2": {"tabs": [], "tab_entries": [], "active": None, "protected": None, "yview": 0.0, "insert": "1.0", "spawned": True},
        }
        self._active_cube = "cube1"
        self.doc_tabs = []
        self.active_tab_idx = -1
        self.multi_file_mode = False
        self.tab_bar = None

        skin = self.skin
        self.editor_font = skin["editor_font"]
        self.gutter_font = skin["gutter_font"]
        self.ui_font = skin["ui_font"]
        self.ui_font_bold = skin["ui_font_bold"]

        self.root.title("AmelieNotepad")
        self._geom_save_job = None
        raw_geom = self.settings.get("window_geometry", "569x640")
        saved_geom = self._sanitize_geometry(raw_geom)
        size_only = saved_geom.split("+")[0]
        w_s, h_s = size_only.lower().split("x", 1)
        if int(w_s) > 1200 or int(h_s) > 1000:
            saved_geom = "569x640"
        self.root.geometry(saved_geom)
        self.root.minsize(370, 440)
        self.root.update_idletasks()
        self._enable_resizable_taskbar_window()
        self.root.geometry(saved_geom)

        self._apply_window_icons()
        self._build_ui()
        self._apply_skin(self.current_skin_key, save=False, use_skin_alpha=True)
        # Shell mode removed
        self._apply_topmost(self.always_on_top, save=False)
        self._bind_events()
        self._start_ipc_server()
        self._start_tray_icon()
        self._schedule_topmost_guard()

        if initial_file and os.path.isfile(initial_file):
            self.load_file(initial_file)
        else:
            readme_path = self._find_asset(["README.md", "readme.md"])
            if readme_path and not getattr(self, "_skip_startup_readme", False):
                self.load_file(readme_path)
            else:
                self._set_saved_snapshot()
                self._update_title()
                self._redraw_gutter()
                self._update_cursor_status()
        self._snapshot_current_tab()
        self._active_cube = "cube1"
        if 0 <= self.active_tab_idx < len(self.doc_tabs):
            init_tab = self.doc_tabs[self.active_tab_idx]
            init_tab["cube"] = "cube1"
            init_tab["core"] = self._core_for_path(self.current_file, "cube1")
            saved_owners = self.settings.get("cube_owners", {})
            self._cube_owners = dict(saved_owners) if isinstance(saved_owners, dict) else {}
            if self.current_file:
                norm_init = os.path.normcase(os.path.abspath(self.current_file))
                self._cube_owners[norm_init] = self._cube_owners.get(norm_init) or "cube1"
                init_tab["cube"] = self._cube_owners[norm_init]
                self._all_doc_tabs = {norm_init: dict(init_tab)}
        self._cube_slots["cube1"]["spawned"] = True
        self._cube_slots["cube2"]["spawned"] = True
        self._cube_state = "dual_active"

        readme_c2 = self._find_asset(["READMECore2.txt", "ReadmeCore2.txt", "readmeCore2.txt"])
        self._cube2_spec_path = os.path.abspath(readme_c2) if readme_c2 and os.path.isfile(readme_c2) else None
        self._cube3d_win = None
        self._cube_face_files = {
            "FRONT": os.path.abspath(self.current_file) if self.current_file else self._find_asset(["README.md", "readme.md"]),
            "RIGHT": None,
            "BACK": None,
            "LEFT": None,
            "TOP": None,
            "BOTTOM": None,
        }
        saved_faces = self.settings.get("cube_face_files")
        if isinstance(saved_faces, dict):
            for side in self.CUBE_FACE_ORDER:
                p = saved_faces.get(side)
                if isinstance(p, str) and p and os.path.exists(p):
                    self._cube_face_files[side] = os.path.abspath(p)
        if self.current_file:
            self._cube_slots["cube1"]["tabs"] = [self.current_file]
            self._cube_slots["cube1"]["active"] = self.current_file
            if not self._cube_face_files["FRONT"]:
                self._cube_face_files["FRONT"] = os.path.abspath(self.current_file)

        self._apply_core_theme_colors()
        self._sync_multifile_visibility()
        self._circuit_pulse_on = True

    @property
    def skin(self):
        return SKINS[self.current_skin_key]

    def _load_settings(self):
        try:
            if os.path.isfile(self.settings_path):
                with open(self.settings_path, "r", encoding="utf-8") as f:
                    return json.load(f)
        except Exception:
            pass
        return {}

    def _sanitize_geometry(self, geom_str):
        default_w, default_h = 370, 440
        try:
            size_part = geom_str.split("+")[0]
            w_s, h_s = size_part.lower().split("x", 1)
            w = max(370, int(w_s))
            h = max(440, int(h_s))
        except Exception:
            w, h = default_w, default_h

        screen_w = max(800, self.root.winfo_screenwidth())
        screen_h = max(600, self.root.winfo_screenheight())
        max_w = int(screen_w * 0.98)
        max_h = int(screen_h * 0.96)
        w = min(w, max_w)
        h = min(h, max_h)

        parts = geom_str.split("+")
        if len(parts) >= 3:
            try:
                x = max(-screen_w, min(int(parts[1]), screen_w * 2 - 200))
                y = max(-screen_h, min(int(parts[2]), screen_h * 2 - 120))
                return f"{w}x{h}+{x}+{y}"
            except Exception:
                pass
        return f"{w}x{h}"

    def _on_root_configure_reflow(self, event):
        if event.widget is not self.root:
            return
        w = event.width
        if w == getattr(self, "_last_tab_reflow_w", None):
            return
        self._last_tab_reflow_w = w
        job = getattr(self, "_tab_reflow_job", None)
        if job is not None:
            try:
                self.root.after_cancel(job)
            except Exception:
                pass
        self._tab_reflow_job = self.root.after(60, self._flush_tab_reflow)

    def _flush_tab_reflow(self):
        self._tab_reflow_job = None
        if getattr(self, "tab_bar", None) and self.tab_bar.winfo_ismapped():
            self._rebuild_tab_bar()

    def _schedule_geometry_save(self, event=None):
        if event is not None and event.widget is not self.root:
            return
        if self.root.state() == "iconic":
            return
        if self._geom_save_job is not None:
            try:
                self.root.after_cancel(self._geom_save_job)
            except Exception:
                pass
        self._geom_save_job = self.root.after(250, self._flush_geometry_save)

    def _flush_geometry_save(self):
        self._geom_save_job = None
        try:
            if self.root.state() == "iconic":
                return
            geom = self.root.geometry()
            if geom and "x" in geom:
                self._save_settings()
        except Exception:
            pass

    def _save_settings(self):
        try:
            geom = self.root.geometry() if self.root.state() != "iconic" else ""
            persisted_locks = sorted(
                p for p in self.locked_files if not self._is_ephemeral_bundle_path(p)
            )
            persisted_markers = {
                p: sorted(lines)
                for p, lines in self.locked_markers.items()
                if p in self.locked_files
                and lines
                and not self._is_ephemeral_bundle_path(p)
            }
            data = {
                "skin": self.current_skin_key,
                "opacity": self.opacity,
                "always_on_top": self.always_on_top,
                "bear_toggle_on": self.bear_toggle_on,
                "bear_img_mode": self.bear_img_mode,
                "window_geometry": geom or self.settings.get("window_geometry", "569x640"),
                "locked_files": persisted_locks,
                "locked_markers": persisted_markers,
                "cube_owners": dict(getattr(self, "_cube_owners", {})),
                "cube_face_files": {
                    side: path
                    for side, path in (getattr(self, "_cube_face_files", {}) or {}).items()
                    if isinstance(path, str) and path
                },
            }
            with open(self.settings_path, "w", encoding="utf-8") as f:
                json.dump(data, f, indent=2)
        except Exception:
            pass

    def _resolve_font(self, preferred_font):
        family = preferred_font[0]
        rest = preferred_font[1:]
        try:
            import tkinter.font as tkfont
            available = {f.lower() for f in tkfont.families(self.root)}
            if family.lower() in available:
                return (family, *rest)
            for fallback in ("Comic Sans MS", "Cascadia Code", "Consolas", "Segoe UI"):
                if fallback.lower() in available:
                    return (fallback, *rest)
        except Exception:
            pass
        return ("Consolas", *rest)

    def _apply_window_icons(self):
        png_candidates = [
            os.path.join(self.res_dir, "AmelieNotepad.png"),
            os.path.join(self.app_dir, "AmelieNotepad.png"),
            os.path.join(self.app_dir, "dist", "AmelieNotepad.png"),
        ]
        png_path = next((p for p in png_candidates if os.path.isfile(p)), None)

        ico_candidates = [
            os.path.join(self.res_dir, "AmelieNotepad.ico"),
            os.path.join(self.app_dir, "AmelieNotepad.ico"),
            os.path.join(self.app_dir, "dist", "AmelieNotepad.ico"),
        ]
        ico_path = next((p for p in ico_candidates if os.path.isfile(p)), None)

        self._status_icon = None
        self._title_logo_icon = None
        self._bear_btn_icon = None
        self._taskbar_icon_img = None

        if png_path:
            try:
                full_img = tk.PhotoImage(file=png_path)
                self._full_icon_img = full_img
                self._taskbar_icon_img = full_img
                self.root.iconphoto(True, full_img)

                status_factor = max(1, full_img.width() // 16)
                self._status_icon = full_img.subsample(status_factor, status_factor)

                logo_factor = max(1, full_img.width() // 20)
                self._title_logo_icon = full_img.subsample(logo_factor, logo_factor)

                loaded = self._load_bear_image() if self.bear_toggle_on else None
                if loaded is not None:
                    self._bear_btn_icon = loaded
                else:
                    btn_factor = max(1, full_img.width() // 96)
                    self._bear_btn_icon = full_img.subsample(btn_factor, btn_factor)
            except Exception:
                pass

        if ico_path and sys.platform == "win32":
            try:
                self.root.iconbitmap(default=ico_path)
            except Exception:
                pass
            try:
                import ctypes
                user32 = ctypes.windll.user32
                hwnd = self._get_top_hwnd()
                IMAGE_ICON = 1
                LR_LOADFROMFILE = 0x00000010
                WM_SETICON = 0x0080
                ICON_SMALL = 0
                ICON_BIG = 1
                hicon_sm = user32.LoadImageW(0, ico_path, IMAGE_ICON, 16, 16, LR_LOADFROMFILE)
                hicon_bg = user32.LoadImageW(0, ico_path, IMAGE_ICON, 32, 32, LR_LOADFROMFILE)
                if hicon_sm:
                    self._hicon_sm = hicon_sm
                    user32.SendMessageW(hwnd, WM_SETICON, ICON_SMALL, hicon_sm)
                if hicon_bg:
                    self._hicon_bg = hicon_bg
                    user32.SendMessageW(hwnd, WM_SETICON, ICON_BIG, hicon_bg)
            except Exception:
                pass

    def _get_top_hwnd(self):
        try:
            import ctypes
            wid = self.root.winfo_id()
            top = ctypes.windll.user32.GetAncestor(wid, 2)
            return top if top else wid
        except Exception:
            return self.root.winfo_id()

    def _ensure_bear_card(self):
        s = self.skin
        if getattr(self, "_bear_card", None) is not None and self._bear_card.winfo_exists():
            return self._bear_card
        card = tk.Toplevel(self.root)
        card.withdraw()
        card.overrideredirect(True)
        card.configure(bg=s["border"])
        if self.always_on_top:
            card.attributes("-topmost", True)
        try:
            card.attributes("-alpha", min(1.0, max(0.82, self.opacity)))
        except Exception:
            pass
        inner = tk.Frame(card, bg=s["bg_panel"], padx=10, pady=8)
        inner.pack(fill=tk.BOTH, expand=True, padx=1, pady=1)
        title = tk.Label(inner, text="Bear.gif", bg=s["bg_panel"], fg=s["title_fg"], font=self.ui_font_bold, anchor="w")
        title.pack(fill=tk.X)
        mode_txt = "Search / Locked" if self.file_locked else "Search / Ready"
        sub = tk.Label(inner, text=mode_txt, bg=s["bg_panel"], fg=s["muted_fg"], font=self.ui_font, anchor="w")
        sub.pack(fill=tk.X)
        card._inner = inner
        card._title = title
        card._sub = sub
        self._bear_card = card
        return card

    def _show_bear_card(self, _event=None):
        card = self._ensure_bear_card()
        s = self.skin
        card.configure(bg=s["border"])
        card._inner.configure(bg=s["bg_panel"])
        card._title.configure(bg=s["bg_panel"], fg=s["title_fg"], font=self.ui_font_bold)
        card._sub.configure(
            text="Search / Locked" if self.file_locked else "Search / Ready",
            bg=s["bg_panel"],
            fg=s["accent"] if self.file_locked else s["muted_fg"],
            font=self.ui_font,
        )
        card.update_idletasks()
        x = self.floating_bear.winfo_rootx() - card.winfo_reqwidth() - 8
        y = self.floating_bear.winfo_rooty() + (self.floating_bear.winfo_height() // 2) - (card.winfo_reqheight() // 2)
        card.geometry(f"+{max(0, x)}+{max(0, y)}")
        card.deiconify()

    def _hide_bear_card(self, _event=None):
        card = getattr(self, "_bear_card", None)
        if card is not None:
            try:
                if card.winfo_exists():
                    card.withdraw()
            except Exception:
                pass
    def _init_multifile_state(self):
        if not hasattr(self, "doc_tabs"):
            self.doc_tabs = []
            self.active_tab_idx = -1
            self.multi_file_mode = False
            self.tab_bar = None

    def _ensure_tab_bar(self):
        s = self.skin
        if getattr(self, "tab_bar", None) is not None and self.tab_bar.winfo_exists():
            self.tab_bar.configure(bg=s["bg_panel"])
            return
        self.tab_bar = tk.Frame(self.outer_frame, bg=s["bg_panel"], height=28)
        self.tab_bar.pack_propagate(False)

    def _cube_tab_paths(self, cube_name):
        owners = getattr(self, "_cube_owners", {})
        tab_paths = [t.get("path") for t in getattr(self, "doc_tabs", []) if t.get("path")]
        owned = set()
        for tab in getattr(self, "doc_tabs", []):
            p = tab.get("path")
            if not p:
                continue
            tab_cube = tab.get("cube") or owners.get(os.path.normcase(os.path.abspath(p)), "cube1")
            if tab_cube == cube_name:
                owned.add(p)
        if owned:
            return owned
        slot = self._cube_slots.get(cube_name, {})
        return {p for p in (slot.get("tabs") or []) if isinstance(p, str) and p}

    def _has_extra_cube_file(self):
        readme_names = {"readme.md", "readmeCore2.txt".lower()}
        for t in getattr(self, "doc_tabs", []):
            p = t.get("path")
            if p and os.path.basename(p).lower() not in readme_names:
                return True
        return False
    def _get_theme_tab_palette(self):
        skin_key = getattr(self, "current_skin_key", DEFAULT_SKIN)
        if skin_key in THEME_TAB_PALETTES:
            return THEME_TAB_PALETTES[skin_key]
        s = self.skin
        return {
            "active_bg": s["highlight_bg"],
            "active_fg": s["highlight_fg"],
            "active_border": s["accent"],
            "dim_bg": "#1b1c22",
            "dim_fg": "#7a7f90",
        }

    def _refresh_cube_indicator_styles(self):
        active_cube = getattr(self, "_active_cube", "cube1")
        palette = self._get_theme_tab_palette()
        has_extra = self._has_extra_cube_file()
        for cube_name, btn in (("cube1", getattr(self, "cube1_btn", None)), ("cube2", getattr(self, "cube2_btn", None))):
            if btn is None or not btn.winfo_exists():
                continue
            is_active = True if not has_extra else (cube_name == active_cube)
            active_bg = palette["active_bg"]
            active_fg = palette["active_fg"]
            idle_bg = palette["dim_bg"]
            idle_fg = palette["dim_fg"]
            btn.configure(
                bg=active_bg if is_active else idle_bg,
                fg=active_fg if is_active else idle_fg,
                activebackground=active_bg,
                activeforeground=active_fg,
                font=self.ui_font_bold if is_active else self.ui_font,
            )

    def _pulse_core_circuit(self, duration_ms=450):
        job = getattr(self, "_circuit_pulse_job", None)
        if job is not None:
            try:
                self.root.after_cancel(job)
            except Exception:
                pass
        self._circuit_pulse_on = True
        self._refresh_cube_indicator_styles()
        self._rebuild_tab_bar()

        def _settle():
            self._circuit_pulse_job = None
            self._circuit_pulse_on = False
            self._refresh_cube_indicator_styles()
            self._rebuild_tab_bar()

        self._circuit_pulse_job = self.root.after(duration_ms, _settle)

    def _cube_debug_log(self, event_name, extra=""):
        try:
            log_path = os.path.join(self.app_dir, "cube_switch_debug.log")
            doc_summary = [
                f"{i}:{os.path.basename(t.get('path') or '?')}@{t.get('cube')}"
                for i, t in enumerate(getattr(self, "doc_tabs", []))
            ]
            s1 = (self._cube_slots.get("cube1") or {}).get("tabs") or []
            s2 = (self._cube_slots.get("cube2") or {}).get("tabs") or []
            other_name = "cube2" if getattr(self, "_active_cube", "cube1") == "cube1" else "cube1"
            other_slot = self._cube_slots.get(other_name) or {}
            other_entries = other_slot.get("tab_entries") or []
            core_picked = getattr(self, "_cube_choice_confirmed", False)
            gate_state = getattr(self, "_last_open_gate_status", "idle")
            cube_state = getattr(self, "_cube_state", None)
            locked = getattr(self, "file_locked", False)
            s1_act = os.path.basename((self._cube_slots.get("cube1") or {}).get("active") or "") or "None"
            s2_act = os.path.basename((self._cube_slots.get("cube2") or {}).get("active") or "") or "None"
            readme_names = {"readme.md", "readmeCore2.txt".lower()}
            all_paths = [
                os.path.basename(t.get("path") or "").lower()
                for t in getattr(self, "doc_tabs", [])
                if t.get("path")
            ]
            extra_files = [p for p in all_paths if p not in readme_names]
            has_extra = bool(extra_files)
            active_cube = getattr(self, "_active_cube", "cube1")
            c1_lit = True if not has_extra else (active_cube == "cube1")
            c2_lit = True if not has_extra else (active_cube == "cube2")
            readme_pair_locked = not has_extra
            line = (
                f"{datetime.datetime.now().strftime('%H:%M:%S.%f')[:-3]} "
                f"[{event_name}] state={cube_state} active={active_cube} "
                f"picked={core_picked} gate={gate_state} locked={locked} "
                f"extra={has_extra} c1_lit={c1_lit} c2_lit={c2_lit} readme_lock={readme_pair_locked} "
                f"idx={getattr(self, 'active_tab_idx', -1)} "
                f"file={os.path.basename(self.current_file or '') or 'None'} "
                f"s1_act={s1_act} s2_act={s2_act} "
                f"tabs={doc_summary} s1={[os.path.basename(p) for p in s1]} "
                f"s2={[os.path.basename(p) for p in s2]} "
                f"other_entries={[os.path.basename(t.get('path') or '') for t in other_entries]}"
                f"{' | ' + extra if extra else ''}\n"
            )
            return
        except Exception:
            pass

    def _switch_cube_indicator(self, cube_name):
        if cube_name not in ("cube1", "cube2"):
            return
        self._cube_debug_log("ENTER", f"target={cube_name}")
        self._init_multifile_state()
        self._snapshot_current_tab()
        prev_order = []
        prev_seen = set()
        for t in list(getattr(self, "doc_tabs", [])):
            p = t.get("path")
            key = os.path.normcase(os.path.abspath(p)) if p else f"__untitled_{id(t)}"
            if key in prev_seen:
                continue
            prev_seen.add(key)
            prev_order.append(key)

        all_tabs = getattr(self, "_all_doc_tabs", {})
        owners = getattr(self, "_cube_owners", {})
        self.protected_range = None
        self._last_protected_range = None
        self._last_search_match = None
        self.text.tag_remove("protected_hl", "1.0", tk.END)
        self.text.tag_remove("protected_hl_blur", "1.0", tk.END)
        self.text.tag_remove("search_active", "1.0", tk.END)
        self.text.tag_remove("save_flash", "1.0", tk.END)
        self.text.tag_remove("sel", "1.0", tk.END)
        cur_cube = getattr(self, "_active_cube", "cube1")
        for t in self.doc_tabs:
            p = t.get("path")
            norm_p = os.path.normcase(os.path.abspath(p)) if p else ""
            key = norm_p or f"__untitled_{id(t)}"
            pinned = owners.get(norm_p) or t.get("cube") or cur_cube
            if norm_p:
                owners[norm_p] = pinned
            all_tabs[key] = dict(
                t,
                cube=pinned,
                marked_lines=set(t.get("marked_lines", ())),
                saved_lines=list(t.get("saved_lines", [])),
            )
        self._cube_owners = owners
        self._all_doc_tabs = all_tabs

        cur_prot = self.protected_range
        if 0 <= self.active_tab_idx < len(self.doc_tabs):
            self.doc_tabs[self.active_tab_idx]["protected_range"] = cur_prot
            cur_tab = self.doc_tabs[self.active_tab_idx]
            cur_key = os.path.normcase(os.path.abspath(cur_tab["path"])) if cur_tab.get("path") else f"__untitled_{id(cur_tab)}"
            if cur_key in all_tabs:
                all_tabs[cur_key]["protected_range"] = cur_prot

        self._finish_cube_switch(cube_name, cur_cube, cur_prot, prev_order, all_tabs, owners)
        self.refresh_cube2_3d_window()

    CUBE_FACE_ORDER = ("FRONT", "RIGHT", "BACK", "LEFT", "TOP", "BOTTOM")
    CUBE_FACE_COLORS = {
        "FRONT": "#38e8ff",
        "RIGHT": "#e879f9",
        "BACK": "#2b1b4d",
        "LEFT": "#c04dff",
        "TOP": "#61ffca",
        "BOTTOM": "#52586b",
    }

    def _is_cube_full(self):
        faces = getattr(self, "_cube_face_files", None)
        if not isinstance(faces, dict):
            return False
        return all(bool(faces.get(side)) for side in self.CUBE_FACE_ORDER)

    def add_program_to_cube(self, target_path, side=None, enforce_cap=False):
        if not target_path:
            return None
        abs_path = os.path.abspath(target_path)
        faces = getattr(self, "_cube_face_files", None)
        if not isinstance(faces, dict):
            faces = {k: None for k in self.CUBE_FACE_ORDER}
            self._cube_face_files = faces
        if side not in self.CUBE_FACE_ORDER:
            side = next((k for k in self.CUBE_FACE_ORDER if not faces.get(k)), None)
            if side is None:
                if enforce_cap:
                    return None
                side = "RIGHT"
        elif enforce_cap and faces.get(side) and faces.get(side) != abs_path:
            return None
        faces[side] = abs_path
        self._save_settings()
        self.refresh_cube2_3d_window()
        if hasattr(self, "_rebuild_tab_bar"):
            self._rebuild_tab_bar()
        return side

    def prompt_add_cube_program(self, side=None, enforce_cap=False):
        parent = self._cube3d_win if getattr(self, "_cube3d_win", None) and self._cube3d_win.winfo_exists() else self.root
        if enforce_cap:
            if side in self.CUBE_FACE_ORDER:
                faces = getattr(self, "_cube_face_files", {}) or {}
                if faces.get(side):
                    messagebox.showinfo("Cube Face Full", f"{side} is already assigned. Clear it first to replace.", parent=parent)
                    return
            elif self._is_cube_full():
                messagebox.showinfo("Cube Full", "All 6 C2 cube faces are already assigned. Clear a face first.", parent=parent)
                return
        path = filedialog.askopenfilename(
            parent=parent,
            title="Add File or Program to Cube Side",
            filetypes=[("All Files", "*.*"), ("Programs & Scripts", "*.exe *.py *.bat *.ps1 *.cmd")],
        )
        if path:
            self.add_program_to_cube(path, side=side, enforce_cap=enforce_cap)

    def put_file_in_cube_side(self, filepath, side=None):
        return self.add_program_to_cube(filepath, side=side)

    def clear_cube_side(self, side):
        faces = getattr(self, "_cube_face_files", None)
        if isinstance(faces, dict) and side in faces:
            faces[side] = None
            self._save_settings()
            self.refresh_cube2_3d_window()

    def _cube2_file_count(self):
        owners = getattr(self, "_cube_owners", {}) or {}
        paths = set()
        for tab in getattr(self, "doc_tabs", []):
            p = tab.get("path")
            if not p:
                continue
            norm = os.path.normcase(os.path.abspath(p))
            cube = tab.get("cube") or owners.get(norm) or "cube1"
            if cube == "cube2":
                paths.add(norm)
        slot_tabs = (self._cube_slots.get("cube2") or {}).get("tabs") or []
        for p in slot_tabs:
            if p:
                norm = os.path.normcase(os.path.abspath(p))
                if owners.get(norm, "cube2") == "cube2":
                    paths.add(norm)
        return len(paths)

    def _sync_cube2_file_to_3d(self, filepath):
        if not filepath:
            return None
        abs_path = os.path.abspath(filepath)
        norm_path = os.path.normcase(abs_path)
        faces = getattr(self, "_cube_face_files", None)
        if not isinstance(faces, dict):
            faces = {k: None for k in self.CUBE_FACE_ORDER}
            self._cube_face_files = faces

        for side in self.CUBE_FACE_ORDER:
            existing = faces.get(side)
            if existing and os.path.normcase(os.path.abspath(existing)) == norm_path:
                return side

        free_side = next((side for side in self.CUBE_FACE_ORDER if not faces.get(side)), None)
        if free_side is None:
            return None

        faces[free_side] = abs_path
        self._save_settings()
        self.refresh_cube2_3d_window()
        return free_side

    def sync_cube_sides_from_tabs(self, max_sides=6):
        faces = getattr(self, "_cube_face_files", None)
        if not isinstance(faces, dict):
            faces = {k: None for k in self.CUBE_FACE_ORDER}
            self._cube_face_files = faces

        readme = self._find_asset(["README.md", "readme.md"])
        if readme and not faces.get("FRONT"):
            faces["FRONT"] = os.path.abspath(readme)

        tab_paths = []
        seen = set()
        for tab in getattr(self, "doc_tabs", []):
            p = tab.get("path")
            if not p or not os.path.isfile(p):
                continue
            ap = os.path.abspath(p)
            norm = os.path.normcase(ap)
            if norm in seen:
                continue
            seen.add(norm)
            tab_paths.append(ap)
            if len(tab_paths) >= max_sides:
                break

        order = self.CUBE_FACE_ORDER[:max_sides]
        idx = 0
        for side in order:
            if side == "FRONT" and faces.get("FRONT"):
                continue
            while idx < len(tab_paths):
                candidate = tab_paths[idx]
                idx += 1
                if os.path.normcase(candidate) == os.path.normcase(faces.get("FRONT") or "") and side != "FRONT":
                    continue
                faces[side] = candidate
                break

        self._save_settings()
        self.refresh_cube2_3d_window()
        return faces

    def _cube3d_face_items(self):
        faces = getattr(self, "_cube_face_files", None)
        if not isinstance(faces, dict):
            faces = {k: None for k in self.CUBE_FACE_ORDER}
            self._cube_face_files = faces
        if self.current_file and not faces.get("FRONT"):
            faces["FRONT"] = os.path.abspath(self.current_file)
        side_by_verts = {
            (0, 1, 2, 3): "BACK",
            (4, 5, 6, 7): "FRONT",
            (0, 4, 7, 3): "LEFT",
            (1, 5, 6, 2): "RIGHT",
            (3, 2, 6, 7): "TOP",
            (0, 1, 5, 4): "BOTTOM",
        }
        items = []
        for idxs, side in side_by_verts.items():
            path = faces.get(side)
            label = f"{side}: {os.path.basename(path)}" if path else f"{side} (+ Add)"
            items.append((idxs, side, path, label, self.CUBE_FACE_COLORS[side]))
        return items

    def refresh_cube2_3d_window(self):
        win = getattr(self, "_cube3d_win", None)
        if win is not None and win.winfo_exists() and hasattr(win, "_reload_faces"):
            win._reload_faces()

    def open_cube2_3d_window(self):
        import math

        if self._cube3d_win is not None and self._cube3d_win.winfo_exists():
            self._cube3d_win.lift()
            self._cube3d_win.focus_force()
            self.refresh_cube2_3d_window()
            return

        win = tk.Toplevel(self.root)
        self._cube3d_win = win
        win.title("Cube Core 2 - 6-Sided File Cube")
        win.geometry("480x520")
        win.configure(bg=self.skin["bg_main"])
        if self.always_on_top:
            win.attributes("-topmost", True)
        win.deiconify()
        win.lift()
        win.focus_force()

        bar = tk.Frame(win, bg=self.skin["bg_panel"], padx=8, pady=6)
        bar.pack(side=tk.TOP, fill=tk.X)
        tk.Button(
            bar,
            text="+ Add File / Program",
            command=self.prompt_add_cube_program,
            bg=self.skin["bg_input"],
            fg=self.skin["accent"],
            relief=tk.FLAT,
            padx=10,
            pady=3,
            font=self.ui_font_bold,
            cursor="hand2",
        ).pack(side=tk.LEFT)

        status_var = tk.StringVar(value="Drag to rotate · Click to open/launch · Right-click face")
        tk.Label(
            bar,
            textvariable=status_var,
            bg=self.skin["bg_panel"],
            fg=self.skin["muted_fg"],
            font=self.ui_font,
            anchor="e",
        ).pack(side=tk.RIGHT, padx=(8, 0))

        canvas = tk.Canvas(win, bg=self.skin["bg_main"], highlightthickness=0)
        canvas.pack(fill=tk.BOTH, expand=True)

        verts = [
            (-1, -1, -1), (1, -1, -1), (1, 1, -1), (-1, 1, -1),
            (-1, -1,  1), (1, -1,  1), (1, 1,  1), (-1, 1,  1),
        ]
        faces = self._cube3d_face_items()
        drawn_polys = []
        state = {"ax": 0.55, "ay": 0.75, "drag": None, "moved": False, "hover": False, "job": None}

        def _reload_faces():
            faces[:] = self._cube3d_face_items()

        win._reload_faces = _reload_faces

        def hit_face(x, y):
            for poly_id, side, path in reversed(drawn_polys):
                coords = canvas.coords(poly_id)
                if len(coords) >= 8:
                    xs, ys = coords[0::2], coords[1::2]
                    if min(xs) <= x <= max(xs) and min(ys) <= y <= max(ys):
                        return side, path
            return None, None

        def on_motion(e):
            state["hover"] = True
            side, path = hit_face(e.x, e.y)
            if not side:
                status_var.set("Drag to rotate · Click to open/launch · Right-click face")
            elif path and os.path.exists(path):
                kind = "launch" if path.lower().endswith((".exe", ".bat", ".cmd", ".com", ".ps1")) else "doc"
                status_var.set(f"{side} ({kind}): {path}")
            else:
                status_var.set(f"{side}: empty (click + Add or right-click)")

        def on_leave(_e):
            state["hover"] = False
            if not state["drag"]:
                status_var.set("Drag to rotate · Click to open/launch · Right-click face")

        def on_press(e):
            state["drag"] = (e.x, e.y)
            state["moved"] = False

        def on_drag(e):
            if not state["drag"]:
                return
            dx, dy = e.x - state["drag"][0], e.y - state["drag"][1]
            if abs(dx) + abs(dy) > 3:
                state["moved"] = True
            state["ay"] += dx * 0.012
            state["ax"] += dy * 0.012
            state["drag"] = (e.x, e.y)

        def on_release(e):
            was_click = state["drag"] is not None and not state["moved"]
            state["drag"] = None
            if not was_click:
                return
            _side, path = hit_face(e.x, e.y)
            if path and os.path.isfile(path):
                if path.lower().endswith((".exe", ".bat", ".cmd", ".com")):
                    os.startfile(path)
                else:
                    self._active_cube = "cube2" if os.path.basename(path).lower() != "readme.md" else "cube1"
                    self.load_file(path)

        def on_right_click(e):
            side, path = hit_face(e.x, e.y)
            if not side:
                return "break"
            menu = tk.Menu(win, tearoff=0)
            menu.add_command(label=f"Assign to {side}...", command=lambda s=side: self.prompt_add_cube_program(side=s))
            if path and os.path.exists(path):
                menu.add_command(
                    label="Open Folder",
                    command=lambda p=path: os.startfile(os.path.dirname(os.path.abspath(p))),
                )
                menu.add_command(label=f"Clear {side}", command=lambda s=side: self.clear_cube_side(s))
            try:
                menu.tk_popup(e.x_root, e.y_root)
            finally:
                menu.grab_release()
            return "break"

        canvas.bind("<Motion>", on_motion)
        canvas.bind("<Leave>", on_leave)
        canvas.bind("<ButtonPress-1>", on_press)
        canvas.bind("<B1-Motion>", on_drag)
        canvas.bind("<ButtonRelease-1>", on_release)
        canvas.bind("<Button-3>", on_right_click)

        def render():
            if not win.winfo_exists():
                return
            canvas.delete("all")
            drawn_polys.clear()
            w = max(1, canvas.winfo_width())
            h = max(1, canvas.winfo_height())
            cx, cy = w / 2, h / 2
            scale = min(w, h) * 0.24

            ca, sa = math.cos(state["ax"]), math.sin(state["ax"])
            cb, sb = math.cos(state["ay"]), math.sin(state["ay"])

            rot = []
            for x, y, z in verts:
                x1 = x * cb + z * sb
                z1 = -x * sb + z * cb
                y2 = y * ca - z1 * sa
                z2 = y * sa + z1 * ca
                rot.append((x1, y2, z2))

            projected = []
            for idxs, side, path, label, color in faces:
                pts3 = [rot[i] for i in idxs]
                avg_z = sum(p[2] for p in pts3) / 4.0
                pts2 = []
                for x, y, z in pts3:
                    fov = 4.2 / (4.2 - z)
                    pts2.append((cx + x * scale * fov, cy - y * scale * fov))
                projected.append((avg_z, pts2, side, path, label, color))

            projected.sort(key=lambda item: item[0])
            for _z, pts2, _side, path, label, color in projected:
                flat = [coord for pt in pts2 for coord in pt]
                poly_id = canvas.create_polygon(flat, fill=color, outline=self.skin["border"], width=2)
                drawn_polys.append((poly_id, _side, path))
                mx = sum(p[0] for p in pts2) / 4.0
                my = sum(p[1] for p in pts2) / 4.0
                canvas.create_text(mx, my, text=label, fill="#090b0f", font=self.ui_font_bold)

            if not state["drag"] and not state["hover"]:
                state["ay"] += 0.015
            state["job"] = win.after(24, render)

        def on_close():
            if state["job"]:
                try:
                    win.after_cancel(state["job"])
                except Exception:
                    pass
            self._cube3d_win = None
            win.destroy()

        win.protocol("WM_DELETE_WINDOW", on_close)
        render()

    def _finish_cube_switch(self, cube_name, cur_cube, cur_prot, prev_order, all_tabs, owners):
        def _dedupe_entries(entries, target_cube):
            seen = {}
            ordered = []
            for t in entries:
                p = t.get("path")
                norm_p = os.path.normcase(os.path.abspath(p)) if p else ""
                key = norm_p or f"__untitled_{id(t)}"
                pinned_cube = (
                    owners.get(norm_p)
                    or all_tabs.get(key, {}).get("cube")
                    or t.get("cube")
                    or target_cube
                )
                entry = dict(
                    t,
                    cube=pinned_cube,
                    marked_lines=set(t.get("marked_lines", ())),
                    saved_lines=list(t.get("saved_lines", [])),
                )
                if key in seen:
                    ordered[seen[key]] = entry
                else:
                    seen[key] = len(ordered)
                    ordered.append(entry)
            return ordered

        for t in list(self.doc_tabs):
            p = t.get("path")
            if p and os.path.basename(p).lower() == "readme.md":
                k = os.path.normcase(os.path.abspath(p))
                all_tabs.setdefault(k, dict(t, cube=t.get("cube") or "cube1"))
        self._all_doc_tabs = all_tabs

        active_slot = self._cube_slots.setdefault(cur_cube, {})
        cur_ordered = [
            t for t in _dedupe_entries(list(self.doc_tabs), cur_cube)
            if (t.get("cube") or cur_cube) == cur_cube
        ]
        active_slot.update({
            "tabs": [t.get("path") for t in cur_ordered if t.get("path")],
            "tab_entries": cur_ordered,
            "active": self.current_file if (self.current_file and owners.get(os.path.normcase(os.path.abspath(self.current_file)), cur_cube) == cur_cube) else active_slot.get("active"),
            "protected": cur_prot,
            "yview": self.text.yview()[0],
            "insert": self.text.index("insert"),
            "spawned": True,
        })

        slot = self._cube_slots.setdefault(cube_name, {})
        slot["spawned"] = True
        self._active_cube = cube_name
        self._cube_choice_confirmed = True
        self._cube_state = "cube2_active" if cube_name == "cube2" else "cube1_multi"

        slot_entries = _dedupe_entries(slot.get("tab_entries") or [], cube_name)
        cube_all = _dedupe_entries(
            [t for t in all_tabs.values() if (t.get("cube") or "cube1") == cube_name],
            cube_name,
        )
        if cube_all:
            seen_keys = {
                (os.path.normcase(os.path.abspath(t["path"])) if t.get("path") else f"__untitled_{i}")
                for i, t in enumerate(slot_entries)
            }
            for t in cube_all:
                k = os.path.normcase(os.path.abspath(t["path"])) if t.get("path") else f"__untitled_{id(t)}"
                if k not in seen_keys:
                    slot_entries.append(t)
                    seen_keys.add(k)
        # Ensure README.md is never dropped from cube1's tab list
        if cube_name == "cube1":
            readme_entry = next(
                (
                    t for t in all_tabs.values()
                    if t.get("path") and os.path.basename(t["path"]).lower() == "readme.md"
                ),
                None,
            )
            if readme_entry:
                r_norm = os.path.normcase(os.path.abspath(readme_entry["path"]))
                if not any(
                    t.get("path") and os.path.normcase(os.path.abspath(t["path"])) == r_norm
                    for t in slot_entries
                ):
                    slot_entries.insert(0, dict(readme_entry, cube="cube1"))

        scoped_entries = [
            t for t in slot_entries
            if (t.get("cube") or cube_name) == cube_name
        ]
        deduped_scoped = []
        seen_norms = set()
        for t in scoped_entries:
            p = t.get("path")
            key = os.path.normcase(os.path.abspath(p)) if p else f"__untitled_{id(t)}"
            if key in seen_norms:
                continue
            seen_norms.add(key)
            deduped_scoped.append(t)
        scoped_entries = deduped_scoped

        if scoped_entries:
            self.doc_tabs = scoped_entries
            target_path = slot.get("active") or scoped_entries[0].get("path")
            target_norm = os.path.normcase(os.path.abspath(target_path)) if target_path else None
            match_idx = next(
                (
                    i for i, t in enumerate(self.doc_tabs)
                    if t.get("path") and os.path.normcase(os.path.abspath(t["path"])) == target_norm
                ),
                0,
            )
            self.active_tab_idx = -1
            target_path = slot.get("active") or scoped_entries[0].get("path")
            self._switch_to_tab(match_idx)
        else:
            if cube_name == "cube2" and not slot.get("readme_loaded") and not slot.get("tabs"):
                slot["readme_loaded"] = True
                readme_c2 = getattr(self, "_cube2_spec_path", None) or self._find_asset(
                    ["READMECore2.txt", "ReadmeCore2.txt", "readmeCore2.txt"]
                )
                if readme_c2 and os.path.isfile(readme_c2):
                    self.load_file(readme_c2)
                self._tab_highlight_on = True
                if hasattr(self, "_apply_core_theme_colors"):
                    self._apply_core_theme_colors()
                self._cube_debug_log("EXIT_C2_FALLBACK", f"target={cube_name}")
                self._rebuild_tab_bar()
                self.refresh_cube2_3d_window()
                return
            self.doc_tabs = []
            self.active_tab_idx = -1

        if 0 <= self.active_tab_idx < len(self.doc_tabs):
            cur_tab = self.doc_tabs[self.active_tab_idx]
            cur_tab["cube"] = cube_name
            cur_tab["core"] = self._core_for_path(cur_tab.get("path"), cube_name)
        self._sync_multifile_visibility()
        self._tab_highlight_on = True
        deduped_tabs = []
        seen_keys = set()
        seen_untitled = False
        for t in self.doc_tabs:
            p = t.get("path")
            if not p:
                if seen_untitled:
                    continue
                seen_untitled = True
                deduped_tabs.append(t)
                continue
            key = os.path.normcase(os.path.abspath(p))
            if key in seen_keys:
                continue
            seen_keys.add(key)
            deduped_tabs.append(t)

        other_cube = "cube2" if cube_name == "cube1" else "cube1"
        other_entries = (self._cube_slots.get(other_cube) or {}).get("tab_entries") or []
        for t in other_entries:
            p = t.get("path")
            if not p:
                continue
            key = os.path.normcase(os.path.abspath(p))
            if key in seen_keys:
                continue
            seen_keys.add(key)
            entry_copy = dict(t)
            entry_copy["cube"] = other_cube
            deduped_tabs.append(entry_copy)

        by_key = {}
        for t in deduped_tabs:
            p = t.get("path")
            key = os.path.normcase(os.path.abspath(p)) if p else f"__untitled_{id(t)}"
            by_key[key] = t

        merged_in_place = [by_key[k] for k in prev_order if k in by_key]
        placed = set(prev_order)
        for t in deduped_tabs:
            p = t.get("path")
            key = os.path.normcase(os.path.abspath(p)) if p else f"__untitled_{id(t)}"
            if key not in placed:
                placed.add(key)
                merged_in_place.append(t)

        self.doc_tabs = merged_in_place

        if self.current_file:
            cur_norm = os.path.normcase(os.path.abspath(self.current_file))
            matched = next(
                (
                    i for i, t in enumerate(self.doc_tabs)
                    if t.get("path") and os.path.normcase(os.path.abspath(t["path"])) == cur_norm
                ),
                None,
            )
            if matched is not None:
                self.active_tab_idx = matched

        if self.active_tab_idx >= len(self.doc_tabs):
            self.active_tab_idx = max(0, len(self.doc_tabs) - 1)

        if hasattr(self, "_apply_core_theme_colors"):
            self._apply_core_theme_colors()
        self._cube_debug_log("EXIT", f"target={cube_name}")
        self._rebuild_tab_bar()
        self.refresh_cube2_3d_window()

    def _snapshot_current_tab(self):
        self._init_multifile_state()
        existing_cube = None
        existing_opened = self.opened_text
        if 0 <= self.active_tab_idx < len(self.doc_tabs):
            cur_tab = self.doc_tabs[self.active_tab_idx]
            if cur_tab.get("path") == self.current_file:
                existing_cube = cur_tab.get("cube")
            if "opened_text" in cur_tab:
                existing_opened = cur_tab["opened_text"]
        entry = {
            "path": self.current_file,
            "cube": existing_cube or getattr(self, "_active_cube", "cube1"),
            "core": self._core_for_path(self.current_file, existing_cube or getattr(self, "_active_cube", "cube1")),
            "content": self.text.get("1.0", "end-1c"),
            "opened_text": existing_opened,
            "saved_lines": list(self.saved_lines),
            "marked_lines": set(self.marked_lines),
            "protected_range": self.protected_range,
            "insert": self.text.index("insert"),
        }
        if not entry.get("path"):
            existing_none = [i for i, t in enumerate(self.doc_tabs) if not t.get("path")]
            if existing_none:
                keep_idx = existing_none[0]
                self.doc_tabs[keep_idx] = entry
                for dup_idx in reversed(existing_none[1:]):
                    self.doc_tabs.pop(dup_idx)
                self.active_tab_idx = keep_idx
                return
        if 0 <= self.active_tab_idx < len(self.doc_tabs):
            self.doc_tabs[self.active_tab_idx] = entry
        else:
            self.doc_tabs.append(entry)
            if len(self.doc_tabs) > 12:
                overflow = len(self.doc_tabs) - 12
                del self.doc_tabs[:overflow]
            self.active_tab_idx = len(self.doc_tabs) - 1

        all_tabs = getattr(self, "_all_doc_tabs", None)
        if all_tabs is None:
            all_tabs = {}
            self._all_doc_tabs = all_tabs
        p = entry.get("path")
        key = os.path.normcase(os.path.abspath(p)) if p else f"__untitled_{self.active_tab_idx}"
        all_tabs[key] = dict(
            entry,
            marked_lines=set(entry.get("marked_lines", ())),
            saved_lines=list(entry.get("saved_lines", [])),
        )

    def _open_cube2_tab(self, path):
        prev_cube = getattr(self, "_active_cube", "cube1")
        self._active_cube = "cube2"
        self._tab_highlight_on = True
        try:
            self.load_file(path)
        finally:
            if getattr(self, "_cube_state", None) != "cube2_active":
                self._active_cube = prev_cube
            self._refresh_cube_indicator_styles()
            self._rebuild_tab_bar()

    @staticmethod
    def _blend_hex(fg_hex, bg_hex, t):
        t = max(0.0, min(1.0, float(t)))
        f = (fg_hex or "#000000").lstrip("#")
        b = (bg_hex or "#000000").lstrip("#")
        if len(f) != 6 or len(b) != 6:
            return fg_hex
        fr, fg, fb = int(f[0:2], 16), int(f[2:4], 16), int(f[4:6], 16)
        br, bg, bb = int(b[0:2], 16), int(b[2:4], 16), int(b[4:6], 16)
        r = int(round(fr * t + br * (1.0 - t)))
        g = int(round(fg * t + bg * (1.0 - t)))
        bl = int(round(fb * t + bb * (1.0 - t)))
        return f"#{r:02x}{g:02x}{bl:02x}"
    def _rebuild_tab_bar(self):
        self._ensure_tab_bar()
        s = self.skin
        active_cube = getattr(self, "_active_cube", "cube1")
        owners = getattr(self, "_cube_owners", {})

        primary_bar = getattr(self, "primary_taskbar", None)
        has_primary = primary_bar is not None and primary_bar.winfo_exists()

        for w in list(self.tab_bar.winfo_children()):
            w.destroy()
        if has_primary:
            for w in list(primary_bar.winfo_children()):
                w.destroy()

        self.tab_bar.update_idletasks()
        if has_primary:
            primary_bar.update_idletasks()

        bar_w = self.tab_bar.winfo_width()
        if bar_w <= 1:
            bar_w = max(370, self.root.winfo_width() - 8)
        avail_w = max(80, bar_w - 12)

        def _make_tab_btn(parent, i, tab, is_current_override=False):
            tab_path = tab.get("path")
            tab_norm = os.path.normcase(os.path.abspath(tab_path)) if tab_path else ""
            raw_label = os.path.basename(tab_path) if tab_path else "Untitled"
            label = self._shorten_filename(raw_label, max_len=12)
            death = SKINS["death_veil"]
            tab_cube = owners.get(tab_norm) or tab.get("cube") or active_cube
            if tab_norm:
                owners[tab_norm] = tab_cube
            tab["cube"] = tab_cube
            core_tag = "C2" if tab_cube == "cube2" else "C1"
            label = f"[{core_tag}] {label}"
            is_current = (
                (i == self.active_tab_idx)
                or bool(is_current_override)
                or (
                    bool(current_norm)
                    and bool(tab_norm)
                    and tab_norm == current_norm
                )
            )
            is_dirty = tab.get("content", "").split("\n") != tab.get("saved_lines", [])
            is_locked = bool(tab_path and self._lock_key(tab_path) in self.locked_files)
            flash_idx = getattr(self, "_tab_flash_idx", None)
            is_flashing = (flash_idx == i)
            is_readme = bool(tab_path and os.path.basename(tab_path).lower() == "readme.md")
            core_key = tab_cube if tab_cube in self.CORE_COLORS else "cube1"
            tab["core"] = core_key
            core_lit, core_dim = self.CORE_COLORS[core_key]

            has_extra = self._has_extra_cube_file()
            is_readme_pair = bool(
                tab_path and os.path.basename(tab_path).lower() in ("readme.md", "readmeCore2.txt".lower())
            )
            if not has_extra:
                is_active_core_tab = (bool(is_current) and (tab_cube == active_cube)) or is_readme_pair
            else:
                is_active_core_tab = tab_cube == active_cube
            palette = self._get_theme_tab_palette()
            if is_active_core_tab:
                btn_bg = palette["active_bg"]
                btn_fg = palette["active_fg"]
                border_col = palette["active_border"]
                relief_mode = tk.SOLID
                bd_px = 2
                hi_px = 2
            else:
                btn_bg = palette["dim_bg"]
                btn_fg = palette["dim_fg"]
                border_col = s["gutter_divider"]
                relief_mode = tk.FLAT
                bd_px = 1
                hi_px = 0

            btn = tk.Button(
                parent,
                text=label,
                command=(lambda idx=i: self._switch_to_tab(idx)) if i >= 0 else (lambda p=tab_path: self.load_file(p) if p else None),
                bg=btn_bg,
                fg=btn_fg,
                activebackground=btn_bg,
                activeforeground=btn_fg,
                bd=2 if is_flashing else bd_px,
                relief=tk.SOLID if is_flashing else relief_mode,
                highlightthickness=hi_px,
                highlightbackground=border_col,
                padx=5,
                pady=1,
                font=self.ui_font_bold if is_current else self.ui_font,
                cursor="hand2",
            )
            if len(self.doc_tabs) > 1:
                btn.bind("<Button-3>", lambda e, idx=i: (self._close_tab_at(idx), "break")[1])
            else:
                btn.bind("<Button-3>", lambda e: "break")
            return btn

        current_norm = os.path.normcase(os.path.abspath(self.current_file)) if self.current_file else ""
        remaining_tabs = [
            (
                i,
                tab,
                (i == self.active_tab_idx)
                or (
                    bool(current_norm)
                    and tab.get("path")
                    and os.path.normcase(os.path.abspath(tab["path"])) == current_norm
                ),
            )
            for i, tab in enumerate(self.doc_tabs)
        ]

        if has_primary:
            p_avail = primary_bar.winfo_width()
            if p_avail <= 1:
                p_avail = max(120, bar_w - 220)
            p_used = 0
            still_remaining = []
            for i, tab, is_cur in remaining_tabs:
                btn = _make_tab_btn(primary_bar, i, tab, is_cur)
                btn.update_idletasks()
                need_w = btn.winfo_reqwidth() + 6
                if p_used + need_w <= p_avail or p_used == 0:
                    btn.pack(side=tk.LEFT, padx=(2, 2), pady=3)
                    p_used += need_w
                else:
                    btn.destroy()
                    still_remaining.append((i, tab, is_cur))
            remaining_tabs = still_remaining

        used_w = 0
        for i, tab, is_cur in remaining_tabs:
            btn = _make_tab_btn(self.tab_bar, i, tab, is_cur)
            btn.update_idletasks()
            need_w = btn.winfo_reqwidth() + 6
            if used_w + need_w <= avail_w or used_w == 0:
                btn.pack(side=tk.LEFT, padx=(4, 2), pady=3)
                used_w += need_w
            else:
                btn.destroy()

        pass

    def _animate_tab_add_cascade(self, target_idx, step=0):
        job = getattr(self, "_tab_cascade_job", None)
        if job is not None and step == 0:
            try:
                self.root.after_cancel(job)
            except Exception:
                pass
        if not self.doc_tabs:
            self._tab_flash_idx = None
            self._tab_cascade_job = None
            self._rebuild_tab_bar()
            return
        if step > target_idx:
            # Brief landing hold on the newly added tab before settling
            self._tab_flash_idx = target_idx
            self._tab_cascade_job = None
            self._rebuild_tab_bar()
            self._tab_cascade_job = self.root.after(
                180, lambda: (setattr(self, "_tab_flash_idx", None), self._rebuild_tab_bar())
            )
            return
        self._tab_flash_idx = step
        self._rebuild_tab_bar()
        self._tab_cascade_job = self.root.after(
            65, lambda: self._animate_tab_add_cascade(target_idx, step + 1)
        )

    def _sync_multifile_visibility(self):
        self._init_multifile_state()
        self.multi_file_mode = True
        self._multifile_armed = False
        self._ensure_tab_bar()
        if not self.tab_bar.winfo_ismapped():
            self.tab_bar.pack(side=tk.TOP, fill=tk.X, after=self.top_bar)
        self._rebuild_tab_bar()

    def _sync_multifile_box(self):
        self.multi_file_mode = True
    def _switch_to_tab(self, idx):
        if not (0 <= idx < len(self.doc_tabs)):
            return
        if self.current_file and self._has_unsaved_changes():
            self.save_file(silent=True)
        self._snapshot_current_tab()
        for t in self.doc_tabs:
            t["protected_range"] = None
        self.protected_range = None
        self.text.tag_remove("protected_hl", "1.0", tk.END)
        self.text.tag_remove("protected_hl_blur", "1.0", tk.END)
        self.text.tag_remove("search_active", "1.0", tk.END)
        self.text.tag_remove("save_flash", "1.0", tk.END)
        self.text.tag_remove("sel", "1.0", tk.END)
        self.active_tab_idx = idx
        tab = self.doc_tabs[idx]
        self.current_file = tab["path"]
        self.opened_text = tab.get("opened_text", self.opened_text)
        self._sync_lock_state_for_current_file()
        self.text.delete("1.0", tk.END)
        self.text.insert("1.0", tab["content"])
        self.saved_lines = list(tab["saved_lines"])
        self.marked_lines = set(tab["marked_lines"])
        saved_prot = tab.get("protected_range")
        self.protected_range = None
        tab_cube = tab.get("cube") or getattr(self, "_active_cube", "cube1")
        tab["cube"] = tab_cube
        tab["core"] = tab.get("core") or self._core_for_path(self.current_file, tab_cube)
        if saved_prot:
            self._apply_protected_range(*saved_prot)
        self.text.mark_set("insert", tab["insert"])
        self.text.see(tab["insert"])
        tab_cube = tab.get("cube") or getattr(self, "_active_cube", "cube1")
        if tab_cube in ("cube1", "cube2"):
            self._active_cube = tab_cube
            slot = self._cube_slots.setdefault(tab_cube, {})
            slot["spawned"] = True
            if self.current_file:
                slot["active"] = self.current_file
                if tab_cube == "cube2" or os.path.basename(self.current_file).lower() == "readme.md":
                    self.put_file_in_cube_side(self.current_file, side="FRONT" if os.path.basename(self.current_file).lower() == "readme.md" else None)
        if hasattr(self, "_apply_core_theme_colors"):
            self._apply_core_theme_colors()
        self._update_title()
        self._redraw_gutter()
        self._update_cursor_status()
        self._tab_highlight_on = True
        self._refresh_cube_indicator_styles()
        self._rebuild_tab_bar()

    def _show_tab_context_menu(self, event, idx):
        if not (0 <= idx < len(self.doc_tabs)):
            return
        menu = tk.Menu(self.root, tearoff=0)
        menu.add_command(label="Save Tab", command=lambda i=idx: self._save_tab_at(i))
        menu.add_command(label="Close Tab", command=lambda i=idx: self._close_tab_at(i))
        try:
            menu.tk_popup(event.x_root, event.y_root)
        finally:
            try:
                menu.grab_release()
            except Exception:
                pass

    def _save_tab_at(self, idx):
        if not (0 <= idx < len(self.doc_tabs)):
            return
        if idx == self.active_tab_idx:
            self._snapshot_current_tab()
            self.save_file(silent=False)
            self._snapshot_current_tab()
            self._rebuild_tab_bar()
            return
        tab = self.doc_tabs[idx]
        path = tab["path"]
        if not path:
            self._switch_to_tab(idx)
            self.save_as_file()
            return
        try:
            os.makedirs(os.path.dirname(path), exist_ok=True)
            with open(path, "w", encoding="utf-8", newline="") as f:
                f.write(tab["content"])
                f.flush()
                os.fsync(f.fileno())
            tab["saved_lines"] = tab["content"].split("\n")
            self._rebuild_tab_bar()
        except Exception as exc:
            messagebox.showerror("Save Error", f"Could not save file:\n{exc}")

    def _reset_cube2_for_single_doc(self):
        if hasattr(self, "_cube_slots"):
            self._cube_slots["cube2"] = {
                "tabs": [],
                "active": None,
                "protected": None,
                "yview": 0.0,
                "insert": "1.0",
                "spawned": False,
            }
            if "cube1" in self._cube_slots:
                self._cube_slots["cube1"]["spawned"] = False
        self._active_cube = "cube1"
        if getattr(self, "_cube_state", "idle") == "cube2_active":
            self._cube_state = "idle"
        self._sync_cube2_row()
        self._refresh_cube_indicator_styles()

    def _close_tab_at(self, idx):
        if not (0 <= idx < len(self.doc_tabs)):
            return
        if idx == self.active_tab_idx:
            self._snapshot_current_tab()
        tab = self.doc_tabs[idx]
        if tab["content"].split("\n") != tab["saved_lines"]:
            self._save_tab_at(idx)
        closed_path = tab.get("path")
        closed_norm = os.path.normcase(os.path.abspath(closed_path)) if closed_path else ""
        self.doc_tabs.pop(idx)
        if closed_norm:
            self.doc_tabs = [
                t for t in self.doc_tabs
                if not (t.get("path") and os.path.normcase(os.path.abspath(t["path"])) == closed_norm)
            ]
            all_tabs = getattr(self, "_all_doc_tabs", None)
            if isinstance(all_tabs, dict):
                all_tabs.pop(closed_norm, None)
            owners = getattr(self, "_cube_owners", None)
            if isinstance(owners, dict):
                owners.pop(closed_norm, None)
            for slot in (getattr(self, "_cube_slots", {}) or {}).values():
                if not isinstance(slot, dict):
                    continue
                slot["tabs"] = [
                    p for p in (slot.get("tabs") or [])
                    if not (p and os.path.normcase(os.path.abspath(p)) == closed_norm)
                ]
                slot["tab_entries"] = [
                    t for t in (slot.get("tab_entries") or [])
                    if not (t.get("path") and os.path.normcase(os.path.abspath(t["path"])) == closed_norm)
                ]
                if slot.get("active") and os.path.normcase(os.path.abspath(slot["active"])) == closed_norm:
                    slot["active"] = slot["tabs"][0] if slot["tabs"] else None
        if not self.doc_tabs:
            self.active_tab_idx = -1
            self._multifile_armed = False
            self.current_file = None
            self.saved_lines = []
            self.marked_lines.clear()
            self._clear_protected_highlight()
            self.text.delete("1.0", tk.END)
            self._reset_cube2_for_single_doc()
            self._snapshot_current_tab()
            if self.doc_tabs:
                t0 = self.doc_tabs[0]
                p0 = t0.get("path")
                key0 = os.path.normcase(os.path.abspath(p0)) if p0 else "__untitled_0__"
                self._all_doc_tabs = {
                    key0: dict(
                        t0,
                        cube="cube1",
                        marked_lines=set(t0.get("marked_lines", ())),
                        saved_lines=list(t0.get("saved_lines", [])),
                    )
                }
            self._sync_multifile_visibility()
            self._update_title()
            self._redraw_gutter()
            self._update_cursor_status()
            return
        if idx < self.active_tab_idx:
            self.active_tab_idx -= 1
        elif idx == self.active_tab_idx:
            self.active_tab_idx = min(idx, len(self.doc_tabs) - 1)
            next_tab = self.doc_tabs[self.active_tab_idx]
            self.current_file = next_tab["path"]
            self._sync_lock_state_for_current_file()
            self.text.delete("1.0", tk.END)
            self.text.insert("1.0", next_tab["content"])
            self.saved_lines = list(next_tab["saved_lines"])
            self.marked_lines = set(next_tab["marked_lines"])
            self.protected_range = None
            if next_tab["protected_range"]:
                self._apply_protected_range(*next_tab["protected_range"])
            self.text.mark_set("insert", next_tab["insert"])
            self.text.see(next_tab["insert"])
            self._update_title()
            self._redraw_gutter()
            self._update_cursor_status()
        if len(self.doc_tabs) == 1:
            self.active_tab_idx = 0
            only_tab = self.doc_tabs[0]
            self.current_file = only_tab["path"]
            self._sync_lock_state_for_current_file()
            self._sync_multifile_visibility()
            self._update_title()
            self._redraw_gutter()
            self._update_cursor_status()
        else:
            self._sync_multifile_visibility()

    def _on_text_right_click_multifile(self, event):
        return "break"

    def _build_ui(self):

        s = self.skin

        edge_cfg = {"bg": s["border"], "bd": 0, "highlightthickness": 0}
        self._edge_bars = {
            "n": tk.Frame(self.root, height=1, cursor="sb_v_double_arrow", **edge_cfg),
            "s": tk.Frame(self.root, height=2, cursor="sb_v_double_arrow", **edge_cfg),
            "w": tk.Frame(self.root, width=2, cursor="sb_h_double_arrow", **edge_cfg),
            "e": tk.Frame(self.root, width=2, cursor="sb_h_double_arrow", **edge_cfg),
        }
        self._edge_bars["n"].pack(side=tk.TOP, fill=tk.X)
        self._edge_bars["s"].pack(side=tk.BOTTOM, fill=tk.X)
        self._edge_bars["w"].pack(side=tk.LEFT, fill=tk.Y)
        self._edge_bars["e"].pack(side=tk.RIGHT, fill=tk.Y)

        for edge, bar in self._edge_bars.items():
            bar.bind("<ButtonPress-1>", lambda e, k=edge: (self._begin_edge_resize(k, e), e.widget.grab_set())[0])
            bar.bind("<B1-Motion>", self._drag_edge_resize)
            bar.bind("<ButtonRelease-1>", lambda e: (e.widget.grab_release(), self._end_edge_resize(e))[1])

        self.outer_frame = tk.Frame(self.root, bg=s["border"], bd=0, highlightthickness=0)
        self.outer_frame.pack(fill=tk.BOTH, expand=True, padx=0, pady=0)

        self.title_bar = tk.Frame(self.outer_frame, bg=s["bg_panel"], height=30)
        self.title_bar.pack(side=tk.TOP, fill=tk.X)
        self.title_bar.pack_propagate(False)

        self.title_logo_lbl = None
        if getattr(self, "_title_logo_icon", None):
            self.title_logo_lbl = tk.Label(
                self.title_bar,
                image=self._title_logo_icon,
                bg=s["bg_panel"],
                cursor="fleur",
            )
            self.title_logo_lbl.pack(side=tk.LEFT, padx=(10, 0))

        self.title_lbl = tk.Label(
            self.title_bar,
            text="AMELIE // DESKTOP WORKSPACE",
            bg=s["bg_panel"],
            fg=s["accent"],
            font=s["ui_font_bold"],
            cursor="fleur",
        )
        self.title_lbl.pack(side=tk.LEFT, padx=(6, 10))

        self.lock_btn = tk.Button(
            self.title_bar,
            text="\U0001f513",
            command=self.toggle_file_lock,
            bg=s["bg_panel"],
            fg=s["muted_fg"],
            activebackground=s["bg_input"],
            activeforeground=s["accent"],
            bd=0,
            padx=6,
            pady=0,
            font=("Segoe UI Emoji", 10),
            cursor="hand2",
        )
        self.lock_btn.pack(side=tk.LEFT, padx=(0, 6), pady=(0, 6), anchor="n")

        top_action_style = {
            "bg": s["bg_panel"],
            "fg": s["text_fg"],
            "activebackground": s["bg_input"],
            "activeforeground": s["accent"],
            "bd": 0,
            "padx": 8,
            "pady": 1,
            "font": s["ui_font"],
            "cursor": "hand2",
        }
        self.skin_btn = tk.Button(
            self.title_bar,
            text=f"Skin: {s['label']}",
            command=self._show_skin_menu,
            **top_action_style,
        )
        self.skin_btn.pack(side=tk.LEFT, padx=(0, 4))

        self.save_as_btn = tk.Button(
            self.title_bar,
            text="Save As",
            command=self.save_as_file,
            **top_action_style,
        )
        self.save_as_btn.pack(side=tk.LEFT, padx=(0, 4))

        self.opacity_btn = tk.Button(
            self.title_bar,
            text=f"See-Through: {int(round(self.opacity * 100))}%",
            command=self.cycle_opacity,
            **top_action_style,
        )
        self.opacity_btn.pack(side=tk.LEFT, padx=(0, 4))

        win_btn_style = {
            "bg": s["bg_panel"],
            "fg": s["title_fg"],
            "activebackground": s["bg_input"],
            "activeforeground": s["accent"],
            "bd": 0,
            "padx": 10,
            "pady": 2,
            "font": s["ui_font_bold"],
            "cursor": "hand2",
        }
        self.close_win_btn = tk.Button(self.title_bar, text="\u2715", command=self._on_exit_requested, **win_btn_style)
        self.close_win_btn.pack(side=tk.RIGHT)
        self.min_win_btn = tk.Button(self.title_bar, text="\u2014", command=self._minimize_window, **win_btn_style)
        self.min_win_btn.pack(side=tk.RIGHT)
        self.cube2_btn = tk.Button(
            self.title_bar,
            text="C2",
            command=lambda: self._switch_cube_indicator("cube2"),
            **win_btn_style,
        )
        self.cube2_btn.bind("<Button-3>", lambda _e: (self._switch_cube_indicator("cube2"), self.open_cube2_3d_window(), "break")[2])
        self.cube2_btn.bind("<Button-2>", lambda _e: (self._switch_cube_indicator("cube2"), self.open_cube2_3d_window(), "break")[2])
        self.cube2_btn.pack(side=tk.RIGHT, padx=(1, 6))
        self.cube1_btn = tk.Button(
            self.title_bar,
            text="C1",
            command=lambda: self._switch_cube_indicator("cube1"),
            **win_btn_style,
        )
        self.cube1_btn.pack(side=tk.RIGHT, padx=(0, 1))

        self.top_bar = tk.Frame(self.outer_frame, bg=s["bg_panel"], height=34)
        self.top_bar.pack(side=tk.TOP, fill=tk.X)
        self.top_bar.pack_propagate(False)

        self.top_border = tk.Frame(self.outer_frame, bg=s["border"], height=1)

        btn_style = {
            "bg": s["bg_panel"],
            "fg": s["text_fg"],
            "activebackground": s["bg_input"],
            "activeforeground": s["accent"],
            "bd": 0,
            "padx": 9,
            "pady": 4,
            "font": s["ui_font"],
            "cursor": "hand2",
        }

        self.top_buttons = []

        self.primary_taskbar = tk.Frame(self.top_bar, bg=s["bg_panel"])
        self.primary_taskbar.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(6, 4))

        self.bear_toggle_btn = tk.Button(
            self.top_bar,
            text="Bear: ON" if self.bear_toggle_on else "Bear: OFF",
            command=self._toggle_bear_in_editor,
            **btn_style,
        )
        self.bear_toggle_btn.pack(side=tk.RIGHT, padx=(2, 6))

        self.pin_btn = tk.Button(self.top_bar, text="Pin: ON", command=self.toggle_topmost, **btn_style)
        self.pin_btn.pack(side=tk.RIGHT, padx=2)

        self.top_hint = tk.Label(self.top_bar, text="", bg=s["bg_panel"], fg=s["muted_fg"], font=s["ui_font"])
        self.top_hint.pack(side=tk.RIGHT, padx=4)

        self.search_bar = tk.Frame(self.outer_frame, bg=s["bg_panel"])
        self.search_border = tk.Frame(self.outer_frame, bg=s["border"], height=1)

        self.search_lbl = tk.Label(self.search_bar, text="Find:", bg=s["bg_panel"], fg=s["accent"], font=s["ui_font_bold"])
        self.search_lbl.pack(side=tk.LEFT, padx=(10, 4), pady=4)

        self.search_var = tk.StringVar()
        self.search_entry = tk.Entry(
            self.search_bar, textvariable=self.search_var, exportselection=False,
            bg=s["bg_input"], fg=s["text_fg"], insertbackground=s["accent"],
            selectbackground=s["highlight_bg"], selectforeground=s["highlight_fg"],
            relief=tk.FLAT, font=s["ui_font"], width=26,
        )
        self.search_entry.pack(side=tk.LEFT, padx=4, pady=4, ipady=2)

        self.search_prev_btn = tk.Button(self.search_bar, text="Prev", command=self.prev_match, **btn_style)
        self.search_prev_btn.pack(side=tk.LEFT, padx=1)
        self.search_next_btn = tk.Button(self.search_bar, text="Next", command=self.next_match, **btn_style)
        self.search_next_btn.pack(side=tk.LEFT, padx=1)

        self.search_count_lbl = tk.Label(self.search_bar, text="0 matches", bg=s["bg_panel"], fg=s["muted_fg"], font=s["ui_font"])
        self.search_count_lbl.pack(side=tk.LEFT, padx=6)


        self.search_close_btn = tk.Button(self.search_bar, text="\u2715", command=self.hide_search, **btn_style)
        self.search_close_btn.pack(side=tk.RIGHT, padx=6)

        self.goto_bar = tk.Frame(self.outer_frame, bg=s["bg_panel"])
        self.goto_border = tk.Frame(self.outer_frame, bg=s["border"], height=1)

        self.goto_lbl = tk.Label(self.goto_bar, text="Go to line:", bg=s["bg_panel"], fg=s["accent"], font=s["ui_font_bold"])
        self.goto_lbl.pack(side=tk.LEFT, padx=(10, 4), pady=4)

        self.goto_var = tk.StringVar()
        self.goto_entry = tk.Entry(
            self.goto_bar, textvariable=self.goto_var, exportselection=False,
            bg=s["bg_input"], fg=s["text_fg"], insertbackground=s["accent"],
            selectbackground=s["highlight_bg"], selectforeground=s["highlight_fg"],
            relief=tk.FLAT, font=s["ui_font"], width=12,
        )
        self.goto_entry.pack(side=tk.LEFT, padx=4, pady=4, ipady=2)

        self.goto_jump_btn = tk.Button(self.goto_bar, text="Jump", command=self.execute_goto, **btn_style)
        self.goto_jump_btn.pack(side=tk.LEFT, padx=2)
        self.goto_close_btn = tk.Button(self.goto_bar, text="\u2715", command=self.hide_goto, **btn_style)
        self.goto_close_btn.pack(side=tk.RIGHT, padx=6)

        self.bottom_border = tk.Frame(self.outer_frame, bg=s["border"], height=1)
        self.bottom_border.pack(side=tk.BOTTOM, fill=tk.X)

        self.status_bar = tk.Frame(self.outer_frame, bg=s["bg_panel"], height=24)
        self.status_bar.pack(side=tk.BOTTOM, fill=tk.X)
        self.status_bar.pack_propagate(False)

        self.status_icon_lbl = None
        if self._status_icon:
            self.status_icon_lbl = tk.Label(self.status_bar, image=self._status_icon, bg=s["bg_panel"])
            self.status_icon_lbl.pack(side=tk.LEFT, padx=(8, 4))

        self.status_left = tk.Label(self.status_bar, text="AmelieNotepad", bg=s["bg_panel"], fg=s["accent"], font=s["ui_font_bold"])
        self.status_left.pack(side=tk.LEFT, padx=(2, 8))

        self.status_right = tk.Label(self.status_bar, text="", bg=s["bg_panel"], fg=s["text_fg"], font=s["ui_font"])
        self.status_right.pack(side=tk.RIGHT, padx=10)

        self.editor_container = tk.Frame(self.outer_frame, bg=s["bg_main"])
        self.editor_container.pack(side=tk.TOP, fill=tk.BOTH, expand=True)

        self.gutter = tk.Canvas(self.editor_container, width=66, bg=s["gutter_bg"], highlightthickness=0, bd=0)
        self.gutter.pack(side=tk.LEFT, fill=tk.Y)

        self.gutter_divider = tk.Frame(self.editor_container, bg=s["gutter_divider"], width=1)
        self.gutter_divider.pack(side=tk.LEFT, fill=tk.Y)

        self.v_scroll = SkinScrollbar(self.editor_container, orient=tk.VERTICAL)
        self.v_scroll.pack(side=tk.RIGHT, fill=tk.Y)

        self.h_scroll = SkinScrollbar(self.editor_container, orient=tk.HORIZONTAL)
        self.h_scroll.pack(side=tk.BOTTOM, fill=tk.X)

        self.bg_canvas = tk.Canvas(
            self.editor_container, bg=s["bg_main"], bd=0, highlightthickness=0
        )
        self.bg_canvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

        self.text = tk.Text(
            self.bg_canvas, bg=s["bg_main"], fg=s["text_fg"], exportselection=False,
            insertbackground=s["accent"], insertwidth=2, selectbackground=s["highlight_bg"],
            selectforeground=s["highlight_fg"], font=self.editor_font,
            spacing1=s["line_spacing"], spacing3=s["line_spacing"],
          undo=True, autoseparators=False, maxundo=-1, wrap=tk.NONE, bd=0,
          highlightthickness=0, selectborderwidth=0, padx=10, pady=8,
            yscrollcommand=self._on_text_yscroll, xscrollcommand=self.h_scroll.set,
        )
        self._text_win_id = self.bg_canvas.create_window(0, 0, window=self.text, anchor="nw")
        self.bg_canvas.bind("<Configure>", self._sync_bg_canvas)

        if self._bear_btn_icon:
            self.floating_bear = tk.Label(self.editor_container, image=self._bear_btn_icon, bg=s["bg_panel"], bd=1, relief=tk.SOLID, cursor="hand2")
        else:
            self.floating_bear = tk.Label(self.editor_container, text="\U0001f9f8", bg=s["bg_panel"], fg=s["accent"], font=("Segoe UI Emoji", 14), bd=1, relief=tk.SOLID, cursor="hand2")
        self.floating_bear.bind("<ButtonPress-1>", self._on_bear_press_capture)
        for seq in ("<ButtonRelease-1>", "<B1-Motion>"):
            self.floating_bear.bind(seq, self._focus_editor_only)
        self.floating_bear.bind("<Double-Button-1>", lambda e: (self._open_search_bar_internal(), "break")[1])
        self.floating_bear.bind("<Enter>", self._show_bear_card, add="+")
        self.floating_bear.bind("<Leave>", self._hide_bear_card, add="+")
        self.floating_bear.bind("<Button-3>", lambda e: self.return_to_last_click(), add="+")
        self._md_viewer_win = None


        if self.bear_toggle_on:
            self.floating_bear.place(relx=1.0, x=-34, y=10, anchor="ne")
            self.floating_bear.lift()

        self.v_scroll.command = self._on_scrollbar_y
        self.h_scroll.command = self.text.xview

        for widget in (self.title_bar, self.title_lbl):
            widget.bind("<ButtonPress-1>", self._start_window_drag)
            widget.bind("<B1-Motion>", self._on_window_drag)
            widget.bind("<ButtonRelease-1>", self._stop_window_drag)

    def _enable_resizable_taskbar_window(self):
        if sys.platform != "win32":
            return
        try:
            import ctypes

            user32 = ctypes.windll.user32
            hwnd = self._get_top_hwnd()

            GWL_STYLE = -16
            GWL_EXSTYLE = -20
            WS_THICKFRAME = 0x00040000
            WS_MINIMIZEBOX = 0x00020000
            WS_MAXIMIZEBOX = 0x00010000
            WS_EX_APPWINDOW = 0x00040000
            WS_EX_TOOLWINDOW = 0x00000080

            WS_CAPTION = 0x00C00000
            WS_DLGFRAME = 0x00400000
            WS_BORDER = 0x00800000
            style = user32.GetWindowLongW(hwnd, GWL_STYLE)
            style = (style | WS_THICKFRAME | WS_MINIMIZEBOX | WS_MAXIMIZEBOX) & ~(WS_CAPTION | WS_DLGFRAME | WS_BORDER)
            user32.SetWindowLongW(hwnd, GWL_STYLE, style)

            try:
                dwmapi = ctypes.windll.dwmapi
                DWMWA_WINDOW_CORNER_PREFERENCE = 33
                DWMWCP_DONOTROUND = 1
                DWMWA_BORDER_COLOR = 34
                DWMWA_CAPTION_COLOR = 35
                DWMWA_COLOR_NONE = 0xFFFFFFFE

                corner = ctypes.c_int(DWMWCP_DONOTROUND)
                dwmapi.DwmSetWindowAttribute(
                    hwnd, DWMWA_WINDOW_CORNER_PREFERENCE, ctypes.byref(corner), ctypes.sizeof(corner)
                )

                self._apply_dwm_colors()
            except Exception:
                pass

            ex_style = user32.GetWindowLongW(hwnd, GWL_EXSTYLE)
            ex_style = (ex_style | WS_EX_APPWINDOW) & ~WS_EX_TOOLWINDOW
            user32.SetWindowLongW(hwnd, GWL_EXSTYLE, ex_style)

            WM_NCCALCSIZE = 0x0083
            WM_NCACTIVATE = 0x0086
            GWL_WNDPROC = -4

            is_64 = ctypes.sizeof(ctypes.c_void_p) == 8
            LRESULT = ctypes.c_longlong if is_64 else ctypes.c_long
            WPARAM = ctypes.c_ulonglong if is_64 else ctypes.c_ulong
            LPARAM = ctypes.c_longlong if is_64 else ctypes.c_long
            WNDPROC = ctypes.WINFUNCTYPE(LRESULT, ctypes.c_void_p, ctypes.c_uint, WPARAM, LPARAM)

            SetWindowLongPtr = user32.SetWindowLongPtrW if is_64 else user32.SetWindowLongW
            SetWindowLongPtr.argtypes = [ctypes.c_void_p, ctypes.c_int, WNDPROC]
            SetWindowLongPtr.restype = LRESULT

            CallWindowProc = user32.CallWindowProcW
            CallWindowProc.argtypes = [LRESULT, ctypes.c_void_p, ctypes.c_uint, WPARAM, LPARAM]
            CallWindowProc.restype = LRESULT

            WM_NCHITTEST = 0x0084
            WM_SETCURSOR = 0x0020
            HTLEFT, HTRIGHT, HTTOP, HTTOPLEFT, HTTOPRIGHT = 10, 11, 12, 13, 14
            HTBOTTOM, HTBOTTOMLEFT, HTBOTTOMRIGHT = 15, 16, 17
            BORDER_MARGIN = 12
            CORNER_MARGIN = 15

            user32.LoadCursorW.argtypes = [ctypes.c_void_p, ctypes.c_void_p]
            user32.LoadCursorW.restype = ctypes.c_void_p
            user32.SetCursor.argtypes = [ctypes.c_void_p]
            user32.SetCursor.restype = ctypes.c_void_p
            class RECT(ctypes.Structure):
                _fields_ = [
                    ("left", ctypes.c_long),
                    ("top", ctypes.c_long),
                    ("right", ctypes.c_long),
                    ("bottom", ctypes.c_long),
                ]

            user32.GetWindowRect.argtypes = [ctypes.c_void_p, ctypes.POINTER(RECT)]
            user32.GetWindowRect.restype = ctypes.c_int

            IDC_SIZEWE = 32644
            IDC_SIZENS = 32645
            IDC_SIZENWSE = 32642
            IDC_SIZENESW = 32643
            cur_nwse = user32.LoadCursorW(None, ctypes.c_void_p(IDC_SIZENWSE))
            cur_nesw = user32.LoadCursorW(None, ctypes.c_void_p(IDC_SIZENESW))
            cur_we = user32.LoadCursorW(None, ctypes.c_void_p(IDC_SIZEWE))
            cur_ns = user32.LoadCursorW(None, ctypes.c_void_p(IDC_SIZENS))

            def _hit_test_border(h, lp):
                rect = RECT()
                if not user32.GetWindowRect(h, ctypes.byref(rect)):
                    return None
                val = int(ctypes.c_longlong(lp).value) if is_64 else int(ctypes.c_long(lp).value)
                x = ctypes.c_short(val & 0xFFFF).value
                y = ctypes.c_short((val >> 16) & 0xFFFF).value
                corner_sz = max(BORDER_MARGIN, CORNER_MARGIN)
                in_left = rect.left <= x < rect.left + corner_sz
                in_right = rect.right - corner_sz <= x < rect.right
                in_top = rect.top <= y < rect.top + corner_sz
                in_bottom = rect.bottom - corner_sz <= y < rect.bottom

                if in_top and in_left:
                    return HTTOPLEFT
                if in_top and in_right:
                    return HTTOPRIGHT
                if in_bottom and in_left:
                    return HTBOTTOMLEFT
                if in_bottom and in_right:
                    return HTBOTTOMRIGHT

                # Outside the corner boxes: only straight edges
                if rect.left <= x < rect.left + BORDER_MARGIN:
                    return HTLEFT
                if rect.right - BORDER_MARGIN <= x < rect.right:
                    return HTRIGHT
                if rect.top <= y < rect.top + BORDER_MARGIN:
                    return HTTOP
                if rect.bottom - BORDER_MARGIN <= y < rect.bottom:
                    return HTBOTTOM
                return None

            class POINT(ctypes.Structure):
                _fields_ = [("x", ctypes.c_long), ("y", ctypes.c_long)]

            cursor_map = {
                HTTOPLEFT: cur_nwse,
                HTBOTTOMRIGHT: cur_nwse,
                HTTOPRIGHT: cur_nesw,
                HTBOTTOMLEFT: cur_nesw,
                HTLEFT: cur_we,
                HTRIGHT: cur_we,
                HTTOP: cur_ns,
                HTBOTTOM: cur_ns,
            }

            def _borderless_wndproc(h, msg, wparam, lparam):
                prev = self._prev_wndproc
                if not prev:
                    return 0
                WM_NCPAINT = 0x0085
                if msg == WM_NCACTIVATE:
                    return 1
                if msg == WM_NCPAINT:
                    return 0
                if msg == WM_NCCALCSIZE:
                    return 0 if wparam else CallWindowProc(prev, h, msg, wparam, lparam)
                if msg == WM_NCHITTEST and self.root.state() != "iconic":
                    hit = _hit_test_border(h, lparam)
                    if hit is not None:
                        return hit
                if msg == WM_SETCURSOR and self.root.state() != "iconic":
                    hit_hwnd = wparam
                    hit = int(lparam) & 0xFFFF
                    if hit > 32767:
                        hit -= 65536
                    cur = cursor_map.get(hit)
                    if cur and hit_hwnd == h:
                        user32.SetCursor(cur)
                        return 1
                return CallWindowProc(prev, h, msg, wparam, lparam)

            self._wndproc_ref = WNDPROC(_borderless_wndproc)
            prev_proc = SetWindowLongPtr(hwnd, GWL_WNDPROC, self._wndproc_ref)
            if prev_proc:
                self._prev_wndproc = prev_proc
            else:
                self._wndproc_ref = None
            SWP_FRAMECHANGED = 0x0020
            SWP_NOMOVE = 0x0002
            SWP_NOSIZE = 0x0001
            SWP_NOZORDER = 0x0004
            user32.SetWindowPos(
                hwnd, 0, 0, 0, 0, 0,
                SWP_FRAMECHANGED | SWP_NOMOVE | SWP_NOSIZE | SWP_NOZORDER,
            )
            self.root.update_idletasks()
            self.root.after(20, self._sync_bg_canvas)
        except Exception:
            pass

    def _sync_bg_canvas(self, event=None):
        w = event.width if event else self.bg_canvas.winfo_width()
        h = event.height if event else self.bg_canvas.winfo_height()
        if w <= 1 or h <= 1:
            return
        if getattr(self, "_text_win_id", None) is not None:
            self.bg_canvas.itemconfigure(self._text_win_id, width=w, height=h)

    def _save_if_dirty_quiet(self, backup_tag="presave"):
        try:
            self.root.update_idletasks()
            geom = self.root.geometry()
            if geom and "x" in geom and self.root.state() != "iconic":
                self._save_settings()
        except Exception:
            pass
        if self.current_file and self._has_unsaved_changes():
          self.save_file(silent=True)

    def _minimize_window(self):
        self.hide_search(restore_text_focus=False, clear_tags=False)
        self.hide_goto(restore_text_focus=False)
        if self.current_file and self._has_unsaved_changes():
            self.save_file(silent=True)
        self.root.iconify()

    def _on_window_map(self, _event=None):
        def _on_map_settled():
            self._sync_bg_canvas()
            self._redraw_gutter()
            if self.always_on_top:
                self._set_win32_topmost(True)
            if self.protected_range:
                self._reapply_protected_highlight()

        self.root.after(20, _on_map_settled)

    def _force_win32_text_focus(self):
        if sys.platform == "win32":
            try:
                import ctypes
                user32 = ctypes.windll.user32
                kernel32 = ctypes.windll.kernel32
                hwnd = self._get_top_hwnd()
                fg = user32.GetForegroundWindow()
                fg_tid = user32.GetWindowThreadProcessId(fg, None) if fg else 0
                cur_tid = kernel32.GetCurrentThreadId()
                if fg_tid and fg_tid != cur_tid:
                    user32.AttachThreadInput(fg_tid, cur_tid, True)
                try:
                    user32.SetForegroundWindow(hwnd)
                    user32.SetFocus(self.text.winfo_id())
                finally:
                    if fg_tid and fg_tid != cur_tid:
                        user32.AttachThreadInput(fg_tid, cur_tid, False)
            except Exception:
                pass
        try:
            self.text.configure(insertontime=600, insertofftime=300)
            self.text.focus_force()
        except Exception:
            pass

    def _arm_editor_like_bear(self):
        if self.search_bar.winfo_ismapped():
            self.search_entry.focus_force()
            return False
        if self.goto_bar.winfo_ismapped():
            self.goto_entry.focus_force()
            return False

        target = self.protected_range or getattr(self, "_last_search_match", None)
        self.hide_search(restore_text_focus=False, clear_tags=True)
        self.hide_goto(restore_text_focus=False)
        if target:
            start, end = target
            self._apply_protected_range(start, end)
            self.text.mark_set("insert", end)
            self.text.see(start)
        elif self.protected_range:
            self._reapply_protected_highlight()
        self._force_win32_text_focus()
        return True

    def _activate_from_taskbar(self):
        if self.root.state() != "iconic":
            self.root.lift()
            if self.protected_range:
                self.root.after_idle(self._reapply_protected_highlight)
            self._refresh_cube_indicator_styles()
            if getattr(self, "tab_bar", None) is not None and self.tab_bar.winfo_exists():
                self._rebuild_tab_bar()

    def _flash_activation_target(self, duration_ms=260):
        return
        if self.protected_range:
            start, end = self.protected_range
        elif 0 <= self.current_match_idx < len(self.search_matches):
            start, end = self.search_matches[self.current_match_idx]
        elif getattr(self, "_last_search_match", None):
            start, end = self._last_search_match
        else:
            start, end = "insert linestart", "insert lineend"

        tag = "taskbar_flash"
        self.text.tag_configure(
            tag,
            background=self.skin.get("search_active_bg", "#f59e0b"),
            foreground=self.skin.get("search_active_fg", "#0b101a"),
        )
        self.text.tag_remove(tag, "1.0", tk.END)
        try:
            self.text.tag_add(tag, start, end)
            self.text.tag_raise(tag)
            self.text.see(start)
        except tk.TclError:
            return

        flash_job = getattr(self, "_flash_job", None)
        if flash_job is not None:
            try:
                self.root.after_cancel(flash_job)
            except Exception:
                pass
        self.root.config(cursor="watch")
        self._flash_job = self.root.after(
            duration_ms,
            lambda: (
                self.text.tag_remove(tag, "1.0", tk.END),
                self.root.config(cursor=""),
            ),
        )

    def _start_window_drag(self, event):
        self._win_drag_origin = (
            event.x_root - self.root.winfo_x(),
            event.y_root - self.root.winfo_y(),
        )
        self._drag_target = None
        self._drag_move_job = None
        return "break"

    def _on_window_drag(self, event):
        if not self._win_drag_origin:
            return "break"
        dx, dy = self._win_drag_origin
        self._drag_target = (event.x_root - dx, event.y_root - dy)
        if self._drag_move_job is None:
            self._drag_move_job = self.root.after(12, self._flush_window_drag)
        return "break"

    def _flush_window_drag(self):
        self._drag_move_job = None
        if not self._drag_target:
            return
        x, y = self._drag_target
        if sys.platform == "win32":
            try:
                import ctypes
                hwnd = self._get_top_hwnd()
                SWP_NOSIZE = 0x0001
                SWP_NOZORDER = 0x0004
                SWP_NOACTIVATE = 0x0010
                ctypes.windll.user32.SetWindowPos(
                    hwnd, 0, int(x), int(y), 0, 0,
                    SWP_NOSIZE | SWP_NOZORDER | SWP_NOACTIVATE,
                )
                return
            except Exception:
                pass
        self.root.geometry(f"+{int(x)}+{int(y)}")

    def _stop_window_drag(self, _event=None):
        if self._drag_move_job is not None:
            try:
                self.root.after_cancel(self._drag_move_job)
            except Exception:
                pass
            self._drag_move_job = None
        self._flush_window_drag()
        self._win_drag_origin = None
        self._drag_target = None
        try:
            self._save_settings()
        except Exception:
            pass
        return "break"

    def _start_window_resize(self, event):
        self._resize_origin = (event.x_root, event.y_root, self.root.winfo_width(), self.root.winfo_height())

    def _on_window_resize(self, event):
        if not self._resize_origin:
            return
        sx, sy, sw, sh = self._resize_origin
        w = max(370, int(sw + (event.x_root - sx)))
        h = max(440, int(sh + (event.y_root - sy)))
        self.root.geometry(f"{w}x{h}")

    def _stop_window_resize(self, _event=None):
        self._resize_origin = None
        try:
            self._save_settings()
        except Exception:
            pass

    def _begin_edge_resize(self, edge, event):
        self._edge_resize = {
            "edge": edge,
            "start_x": event.x_root,
            "start_y": event.y_root,
            "x": self.root.winfo_x(),
            "y": self.root.winfo_y(),
            "w": self.root.winfo_width(),
            "h": self.root.winfo_height(),
        }
        
        return "break"

    def _drag_edge_resize(self, event):
        state = getattr(self, "_edge_resize", None)
        if not state:
            return "break"
        edge = state["edge"]
        dx = int(event.x_root - state["start_x"])
        dy = int(event.y_root - state["start_y"])
        min_w, min_h = 370, 440

        x, y, w, h = state["x"], state["y"], state["w"], state["h"]
        if "e" in edge:
            w = max(min_w, state["w"] + dx)
        if "s" in edge:
            h = max(min_h, state["h"] + dy)
        if "w" in edge:
            new_w = max(min_w, state["w"] - dx)
            x = state["x"] + (state["w"] - new_w)
            w = new_w
        if "n" in edge:
            new_h = max(min_h, state["h"] - dy)
            y = state["y"] + (state["h"] - new_h)
            h = new_h

        if (w, h, x, y) != getattr(self, "_last_edge_rect", None):
            self._last_edge_rect = (w, h, x, y)
            if edge in ("w", "n"):
                self.root.geometry(f"{w}x{h}+{x}+{y}")
            else:
                self.root.geometry(f"{w}x{h}")
        return "break"

    def _end_edge_resize(self, _event=None):
        if getattr(self, "_edge_resize", None) is not None:
            self._edge_resize = None
            try:
                self._save_settings()
            except Exception:
                pass
        
        self._sync_bg_canvas()
        return "break"

    def _apply_opacity(self, value, save=True):
        self.opacity = max(0.60, min(1.0, float(value)))
        try:
            self.root.attributes("-alpha", self.opacity)
        except Exception:
            pass
        if hasattr(self, "opacity_btn"):
            self.opacity_btn.configure(text=f"See-Through: {int(round(self.opacity * 100))}%")
        if save:
            self._save_settings()

    def cycle_opacity(self):
        current_pct = int(round(self.opacity * 100))
        steps_pct = [int(round(v * 100)) for v in OPACITY_STEPS]
        next_idx = 0
        for i, p in enumerate(steps_pct):
            if p > current_pct:
                next_idx = i
                break
        self._apply_opacity(OPACITY_STEPS[next_idx], save=True)

    @staticmethod
    def _hex_to_colorref(hex_color):
        c = (hex_color or "#000000").lstrip("#")
        if len(c) != 6:
            return 0
        r, g, b = int(c[0:2], 16), int(c[2:4], 16), int(c[4:6], 16)
        return (b << 16) | (g << 8) | r

    def _apply_dwm_colors(self):
        if sys.platform != "win32":
            return
        try:
            import ctypes
            dwmapi = ctypes.windll.dwmapi
            hwnd = self._get_top_hwnd()
            s = self.skin
            border_ref = ctypes.c_uint32(0xFFFFFFFE)
            caption_ref = ctypes.c_uint32(self._hex_to_colorref(s["bg_panel"]))
            dwmapi.DwmSetWindowAttribute(hwnd, 34, ctypes.byref(border_ref), ctypes.sizeof(border_ref))
            dwmapi.DwmSetWindowAttribute(hwnd, 35, ctypes.byref(caption_ref), ctypes.sizeof(caption_ref))
        except Exception:
            pass

    def _apply_skin(self, skin_key, save=True, use_skin_alpha=True):
        if skin_key not in SKINS:
            return
        self.current_skin_key = skin_key
        s = self.skin
        self.text.tag_remove("save_flash", "1.0", tk.END)

        self.editor_font = self._resolve_font(s["editor_font"])
        self.gutter_font = self._resolve_font(s["gutter_font"])
        self.ui_font = self._resolve_font(s["ui_font"])
        self.ui_font_bold = self._resolve_font(s["ui_font_bold"])

        self.root.configure(bg=s["border"])
        self.outer_frame.configure(bg=s["border"])
        self.outer_frame.pack_configure(padx=0, pady=0)
        if hasattr(self, "_edge_bars"):
            for bar in self._edge_bars.values():
                bar.configure(bg=s["border"])
        self._apply_dwm_colors()

        self.title_bar.configure(bg=s["bg_panel"])
        self.title_lbl.configure(bg=s["bg_panel"], fg=s["accent"], font=self.ui_font_bold)
        for btn in (self.min_win_btn, self.close_win_btn):
            btn.configure(bg=s["bg_panel"], fg=s["title_fg"], activebackground=s["bg_input"], activeforeground=s["accent"], font=self.ui_font_bold)

        self.top_bar.configure(bg=s["bg_panel"])
        if hasattr(self, "primary_taskbar") and self.primary_taskbar.winfo_exists():
            self.primary_taskbar.configure(bg=s["bg_panel"])
        self._tab_highlight_on = True
        if (getattr(self, "multi_file_mode", False) or getattr(self, "_multifile_armed", False)) and getattr(self, "tab_bar", None) is not None:
            self._rebuild_tab_bar()
        if hasattr(self, "_sync_cube2_row"):
            self._sync_cube2_row()
        self._refresh_cube_indicator_styles()
        self.top_border.configure(bg=s["border"])
        self.bottom_border.configure(bg=s["border"])
        self.status_bar.configure(bg=s["bg_panel"])
        self.editor_container.configure(bg=s["bg_main"])
        self.gutter.configure(bg=s["gutter_bg"])
        self.gutter_divider.configure(bg=s["gutter_divider"])

        btn_fg = s["text_fg"]
        btn_cfg = {
            "bg": s["bg_panel"], "fg": btn_fg,
            "activebackground": s["bg_input"], "activeforeground": s["accent"], "font": self.ui_font,
        }
        for b in self.top_buttons + [
            self.bear_toggle_btn, self.skin_btn, self.save_as_btn, self.opacity_btn,
            self.search_prev_btn, self.search_next_btn, self.search_close_btn,
            self.goto_jump_btn, self.goto_close_btn,
        ]:
            b.configure(**btn_cfg)

        self.skin_btn.configure(text=f"Skin: {s['label']}")
        self.bear_toggle_btn.configure(text="Bear: ON" if self.bear_toggle_on else "Bear: OFF")
        self._refresh_pin_button_style()
        self._refresh_lock_button_style()
        self._refresh_cube_indicator_styles()

        self.top_hint.configure(bg=s["bg_panel"], fg=s["muted_fg"], font=self.ui_font)
        self.floating_bear.configure(bg=s["bg_panel"])

        self.search_bar.configure(bg=s["bg_panel"])
        self.search_border.configure(bg=s["border"])
        search_font = (self.ui_font[0], 11)
        search_bold = (self.ui_font[0], 11, "bold")
        self.search_lbl.configure(bg=s["bg_panel"], fg=s["accent"], font=search_bold)
        self.search_entry.configure(bg=s["bg_input"], fg=s["title_fg"], insertbackground=s["accent"], selectbackground=s["highlight_bg"], selectforeground=s["highlight_fg"], font=search_font)
        self.search_count_lbl.configure(bg=s["bg_panel"], fg=s["title_fg"], font=search_bold)

        self.goto_bar.configure(bg=s["bg_panel"])
        self.goto_border.configure(bg=s["border"])
        self.goto_lbl.configure(bg=s["bg_panel"], fg=s["accent"], font=self.ui_font_bold)
        self.goto_entry.configure(bg=s["bg_input"], fg=s["text_fg"], insertbackground=s["accent"], selectbackground=s["highlight_bg"], selectforeground=s["highlight_fg"], font=self.ui_font)

        if self.status_icon_lbl:
            self.status_icon_lbl.configure(bg=s["bg_panel"])
        self.status_left.configure(bg=s["bg_panel"], fg=s["accent"], font=self.ui_font_bold)
        self._update_cursor_status()
        self._update_title()
        self._hide_bear_card()

        self.bg_canvas.configure(bg=s["bg_main"])
        self.text.configure(
            bg=s["bg_main"], fg=s["text_fg"], font=self.editor_font,
            spacing1=s["line_spacing"], spacing3=s["line_spacing"],
            insertbackground=s["accent"], selectbackground=s["highlight_bg"], selectforeground=s["highlight_fg"],
        )
        self._sync_bg_canvas()

        for scrollbar in (self.v_scroll, self.h_scroll):
            scrollbar.configure_palette(s["scroll_trough"], s["scroll_thumb"], s["scroll_active"], s["border"])

        self.text.tag_configure(
            "protected_hl",
            background=s["highlight_bg"],
            foreground=s["highlight_fg"],
            relief=tk.FLAT,
            borderwidth=0,
        )
        self.text.tag_configure(
            "protected_hl_blur",
            background=s["highlight_bg"],
            foreground=s["highlight_fg"],
            relief=tk.FLAT,
            borderwidth=0,
        )
        self.text.tag_configure("marked_line", background=s["marker_row_bg"])
        core_key = self._active_core_key()
        lit_hex, dim_hex = self.CORE_COLORS.get(core_key, (s["highlight_bg"], s["highlight_fg"]))
        self.text.tag_configure("search_hit", background=s["search_hit_bg"], foreground=s["search_hit_fg"])
        self.text.tag_configure("search_active", background=lit_hex, foreground=dim_hex)
        self.text.tag_configure("search_mismatch_bright", **UNIVERSAL_SEARCH_MISMATCH["bright_red_violet"])
        self.text.tag_configure("search_mismatch_dim", **UNIVERSAL_SEARCH_MISMATCH["frog_green_dim"])
        self.text.tag_raise("search_mismatch_bright")
        self.text.tag_raise("search_mismatch_dim")

        target_alpha = s.get("alpha", 0.85) if use_skin_alpha else self.opacity
        self._apply_opacity(target_alpha, save=False)

        if self.search_bar.winfo_ismapped():
            self.update_search_matches()
        if hasattr(self, "_apply_core_theme_colors"):
            self._apply_core_theme_colors()
        else:
            self._refresh_cube_indicator_styles()
        self.root.after_idle(self._redraw_gutter)
        if save:
            self._save_settings()

    def _build_skin_menu(self):
        menu = tk.Menu(self.root, tearoff=0)
        for key in SKIN_ORDER:
            menu.add_command(label=SKINS[key]["label"], command=lambda k=key: self._apply_skin(k, save=True, use_skin_alpha=True))
        self.skin_menu = menu

    def _show_skin_menu(self):
        if getattr(self, "skin_menu", None) is None:
            self._build_skin_menu()
        x = self.skin_btn.winfo_rootx()
        y = self.skin_btn.winfo_rooty() + self.skin_btn.winfo_height()
        try:
            self.skin_menu.tk_popup(x, y)
        finally:
            self.skin_menu.grab_release()

    def _refresh_pin_button_style(self):
        s = self.skin
        bear_bg = self.bear_toggle_btn.cget("bg")
        bear_fg = self.bear_toggle_btn.cget("fg")
        bear_abg = self.bear_toggle_btn.cget("activebackground")
        bear_afg = self.bear_toggle_btn.cget("activeforeground")
        bear_font = self.bear_toggle_btn.cget("font")
        self.pin_btn.configure(
            text="Pin: ON" if self.always_on_top else "Pin: OFF",
            bg=bear_bg,
            fg=bear_fg if self.always_on_top else s["muted_fg"],
            activebackground=bear_abg,
            activeforeground=bear_afg,
            font=bear_font,
        )

    def _set_win32_topmost(self, state):
        try:
            import ctypes
            hwnd = self._get_top_hwnd()
            flag = -1 if state else -2
            ctypes.windll.user32.SetWindowPos(hwnd, flag, 0, 0, 0, 0, 0x0002 | 0x0001 | 0x0010 | 0x0040)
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
                ex_style = ctypes.windll.user32.GetWindowLongW(hwnd, -20)
                if not (ex_style & 0x00000008):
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

    @staticmethod
    def _lock_key(path):
        return os.path.normcase(os.path.abspath(path))

    def _is_ephemeral_bundle_path(self, path):
        if not path:
            return False
        norm = self._lock_key(path)
        res_norm = self._lock_key(self.res_dir)
        app_norm = self._lock_key(self.app_dir)
        if res_norm != app_norm and (norm == res_norm or norm.startswith(res_norm + os.sep)):
            return True
        return "\\_mei" in norm

    def _sync_lock_state_for_current_file(self):
        if self.current_file:
            k = self._lock_key(self.current_file)
            # lock check
            self.file_locked = k in self.locked_files
        else:
            self.file_locked = bool(getattr(self, "_untitled_locked", False))
        self._refresh_lock_button_style()

    def _refresh_lock_button_style(self):
        s = self.skin
        if not hasattr(self, "lock_btn"):
            return
        if self.file_locked:
            self.lock_btn.configure(
                text="\U0001f512",
                bg=s["bg_panel"],
                fg=s["accent"],
                activebackground=s["bg_input"],
                activeforeground=s["title_fg"],
            )
        else:
            self.lock_btn.configure(
                text="\U0001f513",
                bg=s["bg_panel"],
                fg=s["muted_fg"],
                activebackground=s["bg_input"],
                activeforeground=s["accent"],
            )

    def toggle_file_lock(self):
        if self.current_file:
            key = self._lock_key(self.current_file)
            # lock toggled
            if key in self.locked_files:
                self.locked_files.remove(key)
                self.file_locked = False
            else:
                self.locked_files.add(key)
                self.file_locked = True
                if self.marked_lines:
                    self.locked_markers[key] = sorted(self.marked_lines)
            self._save_settings()
        else:
            self._untitled_locked = not self._untitled_locked
            self.file_locked = self._untitled_locked
        self._refresh_lock_button_style()
        self._update_title()
        pending = getattr(self, "_lock_search_job", None)
        if pending is not None:
            try:
                self.root.after_cancel(pending)
            except Exception:
                pass
            self._lock_search_job = None
        if hasattr(self, "top_hint"):
            msg = "Locked (premark only)" if self.file_locked else "Unlocked"
            self.top_hint.config(text=msg, fg=self.skin["muted_fg"])
            self.root.after(1600, lambda: self.top_hint.config(text="", fg=self.skin["muted_fg"]))

    def _bind_events(self):
        self.text.bind("<Control-d>", lambda e: "break")
        self.text.bind("<Control-D>", lambda e: "break")
        self.root.bind("<Control-z>", lambda e: (self._undo_checkpointed("Ctrl+Z"), "break")[1])
        self.root.bind("<Control-Z>", lambda e: (self._undo_checkpointed("Ctrl+Z"), "break")[1])
        self.root.bind("<Alt-z>", lambda e: (self._undo_checkpointed("Alt+Z"), "break")[1])
        self.root.bind("<Alt-Z>", lambda e: (self._undo_checkpointed("Alt+Z"), "break")[1])
        self.root.bind("<Control-o>", lambda e: (self.open_file_dialog(), "break")[1])
        self.root.bind("<Control-r>", lambda e: (self.restore_opened_version(), "break")[1])
        self.root.bind("<Control-R>", lambda e: (self.restore_opened_version(), "break")[1])
        self.root.bind("<Control-s>", lambda e: (self.save_file(silent=False), "break")[1])
        self.root.bind("<Control-S>", lambda e: (self.save_file(silent=False), "break")[1])
        self.root.bind_all("<Control-f>", self._on_ctrl_f, add="+")
        self.root.bind_all("<Control-F>", self._on_ctrl_f, add="+")
        self.root.bind_all("<Control-Key>", self._on_ctrl_key_fallback, add="+")
        self.root.bind("<Control-g>", lambda e: (self.toggle_goto(), "break")[1])
        self.root.bind("<Control-t>", lambda e: (self.toggle_topmost(), "break")[1])
        self.root.bind("<Control-a>", self._select_all_protected)
        self.root.bind("<Alt-a>", self._select_all_protected)
        self.root.bind("<Control-c>", self._copy_protected_or_sel)
        self.root.bind("<Control-x>", self._cut_protected_or_sel)
        self.root.bind("<Control-X>", self._cut_protected_or_sel)
        self.text.bind("<<Cut>>", self._cut_protected_or_sel)
        self.root.bind("<Escape>", self._on_escape)
        self.root.bind("<Configure>", self._schedule_geometry_save)
        self.root.bind("<Configure>", self._on_root_configure_reflow, add="+")
        self.root.bind("<FocusOut>", self._on_root_focus_out)
        self.root.bind("<FocusIn>", self._on_root_focus_in)

        for seq in ("<Double-Button-1>", "<Triple-Button-1>", "<B1-Motion>", "<B1-Leave>", "<B1-Enter>"):
            self.text.unbind_class("Text", seq)
        self.text.bind("<Shift-End>", self._select_to_line_end_protected)
        self.text.bind("<Shift-Home>", self._select_to_line_start_protected)
        self.text.bind("<<Paste>>", self._paste_replace_protected)
        self.text.bind("<Control-Shift-V>", lambda e: self._paste_replace_protected(e, force_exact=True))
        self.text.bind("<ButtonPress-1>", self._on_text_mouse_down)
        self.text.bind("<Double-Button-1>", lambda e: "break")
        self.text.bind("<Triple-Button-1>", lambda e: "break")
        self.text.bind("<B1-Motion>", self._on_text_mouse_drag)
        self.text.bind("<ButtonRelease-1>", self._on_text_mouse_up)
        self.text.bind("<Button-3>", lambda e: "break")
        self.bg_canvas.bind("<Button-3>", lambda e: "break")
        self.gutter.bind("<Button-3>", lambda e: "break")
        self.text.bind("<KeyPress>", self._on_text_key_press)
        self.text.bind("<KeyRelease>", self._on_text_key_release)
        self.text.bind("<Configure>", lambda e: self._redraw_gutter())
        self.text.bind("<MouseWheel>", self._on_text_mousewheel)
        self.gutter.bind("<MouseWheel>", self._on_text_mousewheel)
        self.gutter.bind("<Button-1>", self._on_gutter_click)
        self.gutter.bind("<Shift-Button-1>", self._on_gutter_shift_click)
        self.root.bind("<Control-m>", lambda e: (self._toggle_marker_at_cursor(), "break")[1])
        self.root.bind("<Control-Shift-M>", lambda e: (self._mark_range_to_cursor(), "break")[1])
        self.text.bind("<F2>", self._on_jump_marked_next)
        self.text.bind("<Shift-F2>", self._on_jump_marked_prev)
        self.root.bind_all("<F2>", self._on_jump_marked_next)
        self.root.bind_all("<Shift-F2>", self._on_jump_marked_prev)


        self.search_var.trace_add("write", lambda *_: self._schedule_search_update())
        self.text.bind("<Control-v>", self._paste_one_step)
        self.text.bind("<Control-V>", self._paste_one_step)
        self.search_entry.bind("<Control-f>", self._on_ctrl_f)
        self.search_entry.bind("<Control-F>", self._on_ctrl_f)
        self.search_entry.bind("<Control-v>", self._on_search_paste)
        self.search_entry.bind("<Control-V>", self._on_search_paste)
        self.search_entry.bind("<<Paste>>", self._on_search_paste)
        self.search_entry.bind("<Return>", self._on_search_return)
        self.search_entry.bind("<Shift-Return>", lambda e: (self.prev_match(), "break")[1])
        self.goto_entry.bind("<Return>", lambda e: (self.execute_goto(), "break")[1])

        self.root.bind("<" + "Map" + ">", self._on_window_map)
        self.root.protocol("WM_DELETE_WINDOW", self._on_exit_requested)

    def _on_root_focus_out(self, event):
        if event.widget is not self.root:
            return
        self.root.after(25, self._check_focus_lost)

    def _on_root_focus_in(self, event):
        if event.widget is not self.root:
            return
        self._refocus_pending = False
        self._focus_lost_at = 0.0
        if self.always_on_top:
            self._set_win32_topmost(True)
        if self.search_bar.winfo_ismapped() or self.goto_bar.winfo_ismapped():
            return
        if self.protected_range:
            self.root.after_idle(self._reapply_protected_highlight)

    def _check_focus_lost(self):
        try:
            focus_widget = self.root.focus_get()
            if focus_widget is None or self.root.focus_displayof() is None:
                self._focus_lost_at = time.monotonic()
                self._refocus_pending = True
                self._stop_drag_scroll()
                self.is_dragging = False
                self.drag_anchor = None
                self._last_drag_idx = None
                self._drag_cleared_protected = False
                saved_range = self.protected_range
                if self.search_matches:
                    idx = self.current_match_idx if 0 <= self.current_match_idx < len(self.search_matches) else 0
                    self._last_search_match = self.search_matches[idx]
                query = self.search_var.get().strip()
                if query:
                    self._saved_search_query = query
                    if self.current_match_idx >= 0:
                        self._saved_search_idx = self.current_match_idx
                if saved_range:
                    self._apply_protected_highlight_blur()
                if self.search_bar.winfo_ismapped():
                    self.hide_search(restore_text_focus=False, clear_tags=False)
                if self.goto_bar.winfo_ismapped():
                    self.hide_goto(restore_text_focus=False)

                if saved_range:
                    self.protected_range = saved_range
                    self.root.after_idle(self._reapply_protected_highlight)
                if self.always_on_top:
                    self.root.attributes("-topmost", True)
                    self._set_win32_topmost(True)
        except Exception:
            pass


    def _on_escape(self, _event=None):
        if self.search_bar.winfo_ismapped() or self.goto_bar.winfo_ismapped():
            self.hide_search()
            self.hide_goto()
            return "break"
        if self.protected_range:
            self._clear_protected_highlight()
            return "break"

    def _clear_protected_highlight(self):
        if self.protected_range:
            self._last_protected_range = self.protected_range
        self.protected_range = None
        self._last_sel_range = (None, None)
        self.text.tag_remove("protected_hl", "1.0", tk.END)
        self.text.tag_remove("protected_hl_blur", "1.0", tk.END)
        self.text.tag_remove("sel", "1.0", tk.END)
        self._update_cursor_status()

    def _apply_protected_range(self, start_idx, end_idx):
        if self.text.compare(start_idx, "==", end_idx):
            return
        if self.text.compare(start_idx, ">", end_idx):
            start_idx, end_idx = end_idx, start_idx
        self.protected_range = (start_idx, end_idx)
        self.text.tag_remove("protected_hl", "1.0", tk.END)
        self.text.tag_remove("protected_hl_blur", "1.0", tk.END)
        self.text.tag_add("protected_hl", start_idx, end_idx)
        self.text.tag_raise("protected_hl")
        self.text.tag_lower("search_hit", "protected_hl")
        self.text.tag_lower("search_active", "protected_hl")
        self.text.tag_remove("sel", "1.0", tk.END)
        self._update_cursor_status()

    def _get_active_protected_range(self):
        tag_ranges = self.text.tag_ranges("protected_hl")
        if len(tag_ranges) > 2:
            self._clear_protected_highlight()
            return None
        if self.protected_range:
            start, end = self.protected_range
            if self.text.compare(start, "<", end):
                return (start, end)
        if len(tag_ranges) == 2:
            start, end = str(tag_ranges[0]), str(tag_ranges[1])
            if self.text.compare(start, "<", end):
                self.protected_range = (start, end)
                return (start, end)
        return None

    def _select_all_protected(self, event=None):
        if event and event.widget in (self.search_entry, self.goto_entry):
            return
        self._clear_protected_highlight()
        end_idx = self.text.index("end-1c")
        if end_idx != "1.0":
            self._select_all_count_suppressed = True
            self._apply_protected_range("1.0", end_idx)
        return "break"

    def _select_to_line_end_protected(self, _event=None):
        ins = self.text.index("insert")
        end_idx = f"{ins.split('.')[0]}.end"
        if ins != end_idx:
            self._apply_protected_range(ins, end_idx)
        return "break"

    def _select_to_line_start_protected(self, _event=None):
        ins = self.text.index("insert")
        start_idx = f"{ins.split('.')[0]}.0"
        if ins != start_idx:
            self._apply_protected_range(start_idx, ins)
        return "break"

    def _is_click_inside_protected_geometry(self, event):
        if not self.protected_range:
            return False
        start, end = self.protected_range
        clicked_idx = self.text.index(f"@{event.x},{event.y}")
        return self.text.compare(start, "<=", clicked_idx) and self.text.compare(clicked_idx, "<", end)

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
        if x >= self.text.winfo_width() - 4:
            line_no = cur_idx.split(".")[0]
            cur_idx = self.text.index(f"{line_no}.end")
        if cur_idx == getattr(self, "_last_drag_idx", None):
            return
        self._last_drag_idx = cur_idx
        if self.text.compare(self.drag_anchor, "<", cur_idx):
            caret_idx = cur_idx
        elif self.text.compare(cur_idx, "<", self.drag_anchor):
            caret_idx = self.drag_anchor
        else:
            caret_idx = cur_idx
        self.text.mark_set("insert", caret_idx)
        if getattr(self, "_drag_cleared_protected", False) is False:
            self.text.tag_remove("protected_hl", "1.0", tk.END)
            self._drag_cleared_protected = True
        prev_start, prev_end = getattr(self, "_last_sel_range", (None, None))
        if self.text.compare(self.drag_anchor, "<", cur_idx):
            new_start, new_end = self.drag_anchor, cur_idx
        elif self.text.compare(cur_idx, "<", self.drag_anchor):
            new_start, new_end = cur_idx, self.drag_anchor
        else:
            new_start, new_end = None, None
        if (new_start, new_end) != (prev_start, prev_end):
            if prev_start and prev_end:
                self.text.tag_remove("sel", prev_start, prev_end)
                self.text.tag_remove("protected_hl", prev_start, prev_end)
            if new_start and new_end:
                self.protected_range = (new_start, new_end)
                self.text.tag_add("protected_hl", new_start, new_end)
                self.text.tag_raise("protected_hl")
            else:
                self.protected_range = None
            self._last_sel_range = (new_start, new_end)

    def _update_drag_selection_status(self, start_idx=None, end_idx=None):
        try:
            if start_idx and end_idx:
                length = len(self.text.get(start_idx, end_idx))
            else:
                length = len(self._selection_counts_text()) and 0
            label = f"Selected: {length}" if length else ""
            if label == getattr(self, "_last_status_right_label", None):
                return
            self._last_status_right_label = label
            s = self.skin
            fg = s["accent"] if label else s["text_fg"]
            self.status_right.config(text=label, fg=fg)
        except Exception:
            pass

    def _drag_scroll_tick(self):
        self.drag_scroll_job = None
        if not self.is_dragging or not self.drag_anchor or not self._is_window_active():
            self.is_dragging = False
            self.drag_anchor = None
            return
        w, h = self.text.winfo_width(), self.text.winfo_height()
        x, y = self.drag_last_x, self.drag_last_y
        scrolled = False
        edge_dx = max(0, x - (w - 10)) if x > w - 10 else (min(0, x - 10) if x < 10 else 0)
        edge_dy = max(0, y - (h - 10)) if y > h - 10 else (min(0, y - 10) if y < 10 else 0)
        step_x = max(-10, min(10, int(edge_dx * 0.1425) + (2 if edge_dx > 0 else (-2 if edge_dx < 0 else 0))))
        step_y = max(-12, min(12, int(edge_dy * 0.171) + (2 if edge_dy > 0 else (-2 if edge_dy < 0 else 0))))
        if edge_dx:
            self.text.xview_scroll(step_x, "units")
            scrolled = True
        if edge_dy:
            self.text.yview_scroll(step_y, "units")
            scrolled = True
        if scrolled:
            self._update_drag_selection(max(0, min(w - 1, x)), max(0, min(h - 1, y)))
            self._schedule_gutter_redraw()
        self.drag_scroll_job = self.root.after(10, self._drag_scroll_tick)

    def _is_window_active(self):
        if sys.platform == "win32":
            try:
                import ctypes
                fg = ctypes.windll.user32.GetForegroundWindow()
                return fg == self._get_top_hwnd()
            except Exception:
                pass
        return self.root.focus_displayof() is not None


    def hide_search(self, restore_text_focus=True, clear_tags=True):
        if getattr(self, "_search_debounce_job", None) is not None:
            try:
                self.root.after_cancel(self._search_debounce_job)
            except Exception:
                pass
            self._search_debounce_job = None
        self._search_gen = getattr(self, "_search_gen", 0) + 1
        if self.search_matches:
            idx = self.current_match_idx if 0 <= self.current_match_idx < len(self.search_matches) else 0
            self._last_search_match = self.search_matches[idx]
        if self.search_bar.winfo_ismapped():
            self.search_bar.pack_forget()
            self.search_border.pack_forget()
        if clear_tags:
            self.text.tag_remove("search_hit", "1.0", tk.END)
            self.text.tag_remove("search_active", "1.0", tk.END)
            pills_frame = getattr(self, "search_pills_frame", None)
            if pills_frame is not None:
                for widget in pills_frame.winfo_children():
                    widget.destroy()
            self.search_matches = []
            self.current_match_idx = -1
            query = self.search_var.get().strip()
            if query:
                self._saved_search_query = query
                if self.current_match_idx >= 0:
                    self._saved_search_idx = self.current_match_idx
            self.search_count_lbl.config(text="0 matches")
            
            self.search_var.set("")
        if restore_text_focus:
            self.text.focus_set()


    def _apply_protected_highlight_blur(self):
        if not self.protected_range:
            return
        s, e = self.protected_range
        hl = self.skin["highlight_bg"]
        fg = self.skin["highlight_fg"]
        self.text.tag_configure("protected_hl", background=hl, foreground=fg)
        self.text.tag_configure("protected_hl_blur", background=hl, foreground=fg)
        self.text.tag_remove("sel", "1.0", "end")
        self.text.tag_remove("protected_hl_blur", "1.0", "end")
        self.text.tag_add("protected_hl", s, e)
        self.text.tag_raise("protected_hl")
        self.text.tag_lower("marked_line")
        self.root.after(20, lambda: self._reapply_protected_highlight() if self.protected_range else None)

    def _reapply_protected_highlight(self):
        if self.protected_range:
            s, e = self.protected_range
            self.text.tag_remove("sel", "1.0", "end")
            self.text.tag_remove("protected_hl_blur", "1.0", "end")
            self.text.tag_add("protected_hl", s, e)
            self.text.tag_raise("protected_hl")
            self.text.tag_lower("marked_line")

    def _on_text_mouse_down(self, event):
        clicked_idx = self.text.index(f"@{event.x},{event.y}")
        if event.x >= self.text.winfo_width() - 4:
            line_no = clicked_idx.split(".")[0]
            clicked_idx = self.text.index(f"{line_no}.end")
        prev_insert = self.text.index("insert")
        if prev_insert != clicked_idx:
            prev_y = self.text.yview()[0]
            self._last_click_return = (prev_insert, self.protected_range, prev_y)
            self._record_bear_breadcrumb(
                prev_insert,
                protected_range=self.protected_range,
                yview_frac=prev_y,
            )
        self._refocus_pending = False
        self._focus_lost_at = 0.0

        self.hide_goto(restore_text_focus=False)

        if not self._is_window_active():
            self._bring_to_front()
        self.text.focus_set()

        for i, (match_start, match_end) in enumerate(self.search_matches):
            if self.text.compare(match_start, "<=", clicked_idx) and self.text.compare(clicked_idx, "<", match_end):
                self.text.tag_remove("search_hit", match_start, match_end)
                self.text.tag_remove("search_active", match_start, match_end)
                self.search_matches.pop(i)
                self.current_match_idx = -1
                self._last_search_match = None
                self._apply_protected_range(match_start, match_end)
                self.text.mark_set("insert", match_start)
                self.root.after_idle(self._reapply_protected_highlight)
                return "break"

        if self._is_click_inside_protected_geometry(event):
            _start, end = self.protected_range
            self.text.tag_remove("sel", "1.0", tk.END)
            self.text.mark_set("insert", end)
            self._reapply_protected_highlight()
            self._update_cursor_status()
            return "break"

        self._clear_protected_highlight()
        self._select_all_count_suppressed = False
        self._last_protected_range = None
        self._push_undo_checkpoint("click")
        self._last_drag_idx = None
        self._last_sel_range = (None, None)
        self._drag_cleared_protected = False
        self.is_dragging = True
        self.drag_anchor = clicked_idx
        self.drag_last_x, self.drag_last_y = event.x, event.y
        self.text.mark_set("insert", self.drag_anchor)
        self._update_cursor_status()
        return "break"



    def _on_text_mouse_drag(self, event):
        if not self.is_dragging or not self.drag_anchor:
            return "break"
        self.drag_last_x, self.drag_last_y = event.x, event.y
        w, h = self.text.winfo_width(), self.text.winfo_height()
        self._update_drag_selection(max(0, min(w - 1, event.x)), max(0, min(h - 1, event.y)))
        self.root.after_idle(self._update_cursor_status)
        if event.x > w - 10 or event.x < 10 or event.y > h - 10 or event.y < 10:
            if self.drag_scroll_job is None:
                self.drag_scroll_job = self.root.after(16, self._drag_scroll_tick)
        else:
            self._stop_drag_scroll()
        return "break"

    def _on_text_mouse_up(self, _event):
        self._stop_drag_scroll()
        if not self.is_dragging:
            self.drag_anchor = None
            self._last_drag_idx = None
            self._drag_cleared_protected = False
            return "break"
        prev_start, prev_end = getattr(self, "_last_sel_range", (None, None))
        self.is_dragging = False
        self.drag_anchor = None
        self._last_drag_idx = None
        self._last_sel_range = (None, None)
        self._drag_cleared_protected = False

        if prev_start and prev_end and self.text.compare(prev_start, "!=", prev_end):
            lo, hi = (prev_start, prev_end) if self.text.compare(prev_start, "<", prev_end) else (prev_end, prev_start)
            self._apply_protected_range(lo, hi)
            self.text.mark_set("insert", hi)
        else:
            try:
                sel_start, sel_end = self.text.index("sel.first"), self.text.index("sel.last")
                if sel_start != sel_end:
                    self._apply_protected_range(sel_start, sel_end)
                    self.text.mark_set("insert", sel_end)
            except tk.TclError:
                pass
        self._update_cursor_status()
        return "break"

    def _set_win32_clipboard(self, text):
        if sys.platform != "win32":
            return False
        try:
            import ctypes
            user32 = ctypes.windll.user32
            kernel32 = ctypes.windll.kernel32

            kernel32.GlobalAlloc.argtypes = [ctypes.c_uint, ctypes.c_size_t]
            kernel32.GlobalAlloc.restype = ctypes.c_void_p
            kernel32.GlobalLock.argtypes = [ctypes.c_void_p]
            kernel32.GlobalLock.restype = ctypes.c_void_p
            kernel32.GlobalUnlock.argtypes = [ctypes.c_void_p]
            kernel32.GlobalUnlock.restype = ctypes.c_int
            kernel32.GlobalFree.argtypes = [ctypes.c_void_p]
            kernel32.GlobalFree.restype = ctypes.c_void_p

            user32.OpenClipboard.argtypes = [ctypes.c_void_p]
            user32.OpenClipboard.restype = ctypes.c_int
            user32.EmptyClipboard.argtypes = []
            user32.EmptyClipboard.restype = ctypes.c_int
            user32.SetClipboardData.argtypes = [ctypes.c_uint, ctypes.c_void_p]
            user32.SetClipboardData.restype = ctypes.c_void_p
            user32.CloseClipboard.argtypes = []
            user32.CloseClipboard.restype = ctypes.c_int

            win_text = text.replace("\r\n", "\n").replace("\n", "\r\n").replace("\x00", "")
            raw = win_text.encode("utf-16-le") + b"\x00\x00"

            GMEM_MOVEABLE = 0x0002
            CF_UNICODETEXT = 13

            h_mem = kernel32.GlobalAlloc(GMEM_MOVEABLE, len(raw))
            if not h_mem:
                return False
            ptr = kernel32.GlobalLock(h_mem)
            if not ptr:
                kernel32.GlobalFree(h_mem)
                return False
            ctypes.memmove(ptr, raw, len(raw))
            kernel32.GlobalUnlock(h_mem)

            opened = False
            for _ in range(5):
                if user32.OpenClipboard(self._get_top_hwnd()):
                    opened = True
                    break
                time.sleep(0.01)
            if not opened:
                kernel32.GlobalFree(h_mem)
                return False
            try:
                user32.EmptyClipboard()
                if not user32.SetClipboardData(CF_UNICODETEXT, h_mem):
                    kernel32.GlobalFree(h_mem)
                    return False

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
            txt = self.text.get(*self.protected_range)
        elif self.text.tag_ranges("sel"):
            txt = self.text.get(tk.SEL_FIRST, tk.SEL_LAST)
        if txt:
            self._last_clipboard = txt
            self._last_output_undo = None
            self._push_undo_checkpoint("copy")
            if not self._set_win32_clipboard(txt):
                self.root.clipboard_clear()
                self.root.clipboard_append(txt)
                self.root.update()
        return "break"

    def _cut_protected_or_sel(self, event=None):
        if event and event.widget in (self.search_entry, self.goto_entry):
            return
        if self.file_locked:
            return "break"
        active_range = self._get_active_protected_range()
        if active_range:
            start, end = active_range
        elif self.text.tag_ranges("sel"):
            start, end = self.text.index(tk.SEL_FIRST), self.text.index(tk.SEL_LAST)
        else:
            return "break"
        if self.text.compare(start, "==", end):
            return "break"
        if self.text.compare(start, ">", end):
            start, end = end, start

        txt = self.text.get(start, end)
        if txt:
            self._last_clipboard = txt
            self._push_undo_checkpoint("cut")
            if not self._set_win32_clipboard(txt):
                self.root.clipboard_clear()
                self.root.clipboard_append(txt)
                self.root.update()

        if self._should_preserve_paste_indent():
            self._delete_range_trim_blank_indent(start, end, keep_single_newline=False)
        else:
            self.text.edit_separator()
            self.text.delete(start, end)
            self.text.edit_separator()

        self.text.mark_set("insert", start)
        self.text.mark_set("_undo_start", start)
        self.text.mark_gravity("_undo_start", tk.LEFT)
        self.text.mark_set("_undo_end", start)
        self.text.mark_gravity("_undo_end", tk.RIGHT)
        self._last_output_undo = {
            "start": start,
            "end": start,
            "replaced_text": txt,
            "inserted_text": "",
        }
        self._clear_protected_highlight()
        self._on_content_changed()
        self._update_cursor_status()
        return "break"

    EXACT_PASTE_EXTENSIONS = {
        ".yml",
        ".yaml",
        ".py",
        ".mk",
        ".diff",
        ".patch",
        ".tsv",
        ".csv",
        ".log",
        ".ini",
        ".toml",
    }

    def _should_preserve_paste_indent(self):
        if not self.current_file:
            return True
        base = os.path.basename(self.current_file).lower()
        if base in {"makefile", "gnumakefile"}:
            return False
        ext = os.path.splitext(base)[1]
        return ext not in self.EXACT_PASTE_EXTENSIONS

    def _should_reconcile_single_line_indent(self):
        if not self.current_file:
            return True
        base = os.path.basename(self.current_file).lower()
        if base in {"makefile", "gnumakefile"}:
            return False
        ext = os.path.splitext(base)[1]
        return ext not in (self.EXACT_PASTE_EXTENSIONS - {".py"})

    def _paste_one_step(self, event=None):
        if self.file_locked:
            return "break"
        now = time.monotonic()
        if now - getattr(self, "_last_paste_at", 0.0) < 0.05:
            return "break"
        self._last_paste_at = now
        if self._get_active_protected_range() or self.text.tag_ranges("sel"):
            return self._paste_replace_protected(event)
        clip = self._get_clipboard_text_safe()
        if not clip:
            return "break"
        clip_norm = clip.replace("\r\n", "\n")
        start_idx = self.text.index("insert")
        self.text.insert("insert", clip_norm)
        end_idx = self.text.index("insert")
        self.text.mark_set("_undo_start", start_idx)
        self.text.mark_gravity("_undo_start", tk.LEFT)
        self.text.mark_set("_undo_end", end_idx)
        self.text.mark_gravity("_undo_end", tk.RIGHT)
        self._last_output_undo = {
            "start": start_idx,
            "end": end_idx,
            "replaced_text": "",
            "inserted_text": clip_norm,
        }
        self.text.edit_separator()
        self._on_content_changed()
        self._update_cursor_status()
        return "break"

    def _paste_replace_protected(self, _event=None, force_exact=False):
        if self.file_locked:
            return "break"
        active_range = self._get_active_protected_range()
        used_sel = False
        if active_range:
            start, end = active_range
        elif self.text.tag_ranges("sel"):
            start, end = self.text.index(tk.SEL_FIRST), self.text.index(tk.SEL_LAST)
            used_sel = True
        else:
            return
        if self.text.compare(start, "==", end):
            self._clear_protected_highlight()
            return
        clip = self._get_clipboard_text_safe()
        if not clip:
            return "break"

        clip_norm = clip.replace("\r\n", "\n")
        start_line, start_col = map(int, self.text.index(start).split("."))
        end_line, end_col = map(int, self.text.index(end).split("."))
        orig_line = self.text.get(f"{start_line}.0", f"{start_line}.end")
        indent_match = re.match(r"^[ \t]+", orig_line)
        line_indent = indent_match.group(0) if indent_match else ""
        line_end_col = len(orig_line)

        is_single_full_line = (
          not force_exact
          and self._should_reconcile_single_line_indent()
          and start_line == end_line
          and start_col <= len(line_indent)
          and end_col >= line_end_col
          and "\n" not in clip_norm
      )
        if is_single_full_line:
            start = f"{start_line}.0"
            if clip_norm.startswith((" ", "\t")):
                clip = clip_norm
            elif line_indent:
                clip = line_indent + clip_norm.lstrip(" \t")
            else:
                clip = clip_norm
        elif not force_exact and self._should_preserve_paste_indent() and "\n" in clip_norm:
            orig_indents = []
            for ln in range(start_line, end_line + 1):
                txt = self.text.get(f"{ln}.0", f"{ln}.end")
                m = re.match(r"^[ \t]+", txt)
                if m:
                    orig_indents.append(m.group(0))
            base_indent = line_indent or (min(orig_indents, key=len) if orig_indents else "")
            if base_indent:
                has_trailing_nl = clip_norm.endswith("\n")
                parts = clip_norm.split("\n")
                if has_trailing_nl:
                    parts = parts[:-1]
                fixed = [parts[0]]
                for part in parts[1:]:
                    if part and not part.startswith((" ", "\t")):
                        fixed.append(base_indent + part)
                    else:
                        fixed.append(part)
                clip = "\n".join(fixed) + ("\n" if has_trailing_nl else "")

        self._last_search_match = None
        replaced_text = self.text.get(start, end)
        self.text.delete(start, end)
        insert_start = self.text.index(start)
        self.text.insert(insert_start, clip)
        insert_end = self.text.index(f"{insert_start}+{len(clip)}c")
        self.text.mark_set("_undo_start", insert_start)
        self.text.mark_gravity("_undo_start", tk.LEFT)
        self.text.mark_set("_undo_end", insert_end)
        self.text.mark_gravity("_undo_end", tk.RIGHT)
        self._last_output_undo = {
            "start": insert_start,
            "end": insert_end,
            "replaced_text": replaced_text,
            "inserted_text": clip,
        }
        self.text.mark_set("insert", insert_end)
        self.text.edit_separator()
        if used_sel:
            self.text.tag_remove("sel", "1.0", tk.END)
        self._clear_protected_highlight()
        self._on_content_changed()
        self._update_cursor_status()
        return "break"

    def _step_protected_highlight(self, direction):
        active_range = self._get_active_protected_range()
        if not active_range:
            return False

        start, end = active_range
        insert_idx = self.text.index("insert")

        if direction == "right":
            new_end = self.text.index(f"{end}+1c")
            if self.text.compare(insert_idx, "==", start):
                new_start = self.text.index(f"{start}+1c")
                if self.text.compare(new_start, ">=", end):
                    self._clear_protected_highlight()
                    self.text.mark_set("insert", end)
                    return True
                self._apply_protected_range(new_start, end)
                self.text.mark_set("insert", new_start)
                return True
            if self.text.compare(new_end, "==", "end"):
                return True
            self._apply_protected_range(start, new_end)
            self.text.mark_set("insert", new_end)
            return True

        if direction == "left":
            if self.text.compare(insert_idx, "==", start):
                if self.text.compare(start, "<=", "1.0"):
                    return True
                new_start = self.text.index(f"{start}-1c")
                self._apply_protected_range(new_start, end)
                self.text.mark_set("insert", new_start)
                return True
            new_end = self.text.index(f"{end}-1c")
            if self.text.compare(new_end, "<=", start):
                self._clear_protected_highlight()
                self.text.mark_set("insert", start)
                return True
            self._apply_protected_range(start, new_end)
            self.text.mark_set("insert", new_end)
            return True

        return False

    def _delete_range_trim_blank_indent(self, start_idx, end_idx, keep_single_newline=False):
        """Delete [start_idx, end_idx) and collapse any touched line that becomes whitespace-only."""
        if self.text.compare(start_idx, "==", end_idx):
            return False
        if self.text.compare(start_idx, ">", end_idx):
            start_idx, end_idx = end_idx, start_idx

        start_line = int(self.text.index(start_idx).split(".")[0])
        end_line = int(self.text.index(end_idx).split(".")[0])

        self.text.edit_separator()
        self.text.delete(start_idx, end_idx)

        last_line = int(self.text.index("end-1c").split(".")[0])
        hi = min(end_line, last_line)
        lo = max(1, min(start_line, hi))
        for line_no in range(hi, lo - 1, -1):
            line_text = self.text.get(f"{line_no}.0", f"{line_no}.end")
            if line_text and line_text.strip() == "":
                if keep_single_newline:
                    self.text.delete(f"{line_no}.0", f"{line_no}.end")
                elif line_no < last_line:
                    self.text.delete(f"{line_no}.0", f"{line_no}.end+1c")
                else:
                    self.text.delete(f"{line_no}.0", f"{line_no}.end")

        self.text.edit_separator()
        return True

    def _on_text_key_press(self, event):
        if self.file_locked:
            return "break"
        if not (event.state & 0x4 or event.state & 0x8 or event.state & 0x20000):
            if event.keysym not in ("Shift_L", "Shift_R", "Control_L", "Control_R", "Alt_L", "Alt_R", "Caps_Lock"):
                if event.keysym == "space" or event.char == " ":
                    try:
                        self.text.edit_separator()
                    except tk.TclError:
                        pass
        if event.keysym.lower() == "v" and (event.state & 0x4 or event.state & 0x20000):
            return "break"
        if event.state & 0x4 or event.state & 0x20000:
            return
        active_range = self._get_active_protected_range()
        if not active_range and event.keysym in ("BackSpace", "Delete") and self.text.tag_ranges("sel"):
            active_range = (self.text.index(tk.SEL_FIRST), self.text.index(tk.SEL_LAST))
        if active_range:

            if event.keysym in ("Shift_L", "Shift_R", "Control_L", "Control_R", "Alt_L", "Alt_R", "Caps_Lock", "Escape"):
                return
            if event.keysym in ("Left", "Right") and not (event.state & 0x1):
                if self._step_protected_highlight("left" if event.keysym == "Left" else "right"):
                    self._update_cursor_status()
                    return "break"
            if event.keysym in ("Up", "Down", "Left", "Right", "Home", "End", "Prior", "Next"):
                self._clear_protected_highlight()
                return

            start, end = active_range
            if self.text.compare(start, "==", end):
                self._clear_protected_highlight()
                return
            self.protected_range = None
            self._last_protected_range = None
            self._last_search_match = None
            self.text.tag_remove("protected_hl", "1.0", tk.END)
            self.text.tag_remove("protected_hl_blur", "1.0", tk.END)
            self.text.tag_remove("sel", "1.0", tk.END)
            if self._should_preserve_paste_indent():
                self._delete_range_trim_blank_indent(start, end, keep_single_newline=False)
            else:
                self.text.edit_separator()
                self.text.delete(start, end)
                self.text.edit_separator()
            self.text.mark_set("insert", start)
            if event.keysym in ("BackSpace", "Delete"):
                self.text.tag_remove("protected_hl", "1.0", tk.END)
                self.text.tag_remove("protected_hl_blur", "1.0", tk.END)
                self._on_content_changed()
                self._update_cursor_status()
                return "break"
            if event.keysym == "Return":
                self.text.insert(start, "\n")
                self.text.edit_separator()
                self._on_content_changed()
                self._update_cursor_status()
                return "break"
            if event.keysym == "Tab":
                self.text.insert(start, "    ")
                self.text.edit_separator()
                self._on_content_changed()
                self._update_cursor_status()
                return "break"
            if event.char and event.char.isprintable():
                self.text.insert(start, event.char)
                self.text.edit_separator()
                self._on_content_changed()
                self._update_cursor_status()
                return "break"

    def _diff_snippet(self, before_text, after_text, max_len=140):
        if before_text == after_text:
            return "(no change)", "(no change)"
        b_lines = before_text.splitlines()
        a_lines = after_text.splitlines()
        total = max(len(b_lines), len(a_lines))
        for i in range(total):
            b_line = b_lines[i] if i < len(b_lines) else "<EOF>"
            a_line = a_lines[i] if i < len(a_lines) else "<EOF>"
            if b_line != a_line:
                prefix = f"L{i + 1}: "
                b_out = (prefix + b_line)[:max_len]
                a_out = (prefix + a_line)[:max_len]
                return b_out, a_out
        return before_text[:max_len], after_text[:max_len]

    def _show_undo_popup(self, key_label, before_text, after_text):
        s = self.skin
        before_snip, after_snip = self._diff_snippet(before_text, after_text)

        win = getattr(self, "_undo_popup_win", None)
        if win is not None:
            try:
                if win.winfo_exists():
                    win.destroy()
            except Exception:
                pass

        win = tk.Toplevel(self.root)
        self._undo_popup_win = win
        win.overrideredirect(True)
        win.configure(bg=s["border"])
        if self.always_on_top:
            win.attributes("-topmost", True)
        try:
            win.attributes("-alpha", min(1.0, max(0.85, self.opacity)))
        except Exception:
            pass

        card = tk.Frame(win, bg=s["bg_panel"], padx=10, pady=8)
        card.pack(fill=tk.BOTH, expand=True, padx=1, pady=1)

        tk.Label(
            card,
            text=f"UNDO ({key_label})",
            bg=s["bg_panel"],
            fg=s["accent"],
            font=self.ui_font_bold,
            anchor="w",
        ).pack(fill=tk.X)

        tk.Label(
            card,
            text=f"Before: {before_snip}",
            bg=s["bg_panel"],
            fg=s["muted_fg"],
            font=self.ui_font,
            anchor="w",
            justify=tk.LEFT,
            wraplength=420,
        ).pack(fill=tk.X, pady=(4, 1))

        tk.Label(
            card,
            text=f"After:  {after_snip}",
            bg=s["bg_panel"],
            fg=s["status_ok_fg"],
            font=self.ui_font,
            anchor="w",
            justify=tk.LEFT,
            wraplength=420,
        ).pack(fill=tk.X)

        win.update_idletasks()
        rx = self.root.winfo_rootx() + 14
        ry = self.root.winfo_rooty() + self.root.winfo_height() - win.winfo_height() - 34
        win.geometry(f"+{rx}+{max(0, ry)}")

        job = getattr(self, "_undo_popup_job", None)
        if job is not None:
            try:
                self.root.after_cancel(job)
            except Exception:
                pass

        def _close_popup():
            if getattr(self, "_undo_popup_win", None) is win:
                self._undo_popup_win = None
            try:
                if win.winfo_exists():
                    win.destroy()
            except Exception:
                pass

        win.bind("<Button-1>", lambda _e: _close_popup())
        self._undo_popup_job = self.root.after(2600, _close_popup)

    def _record_paste_span(self, start_idx, end_idx, pasted_text):
        self._paste_seq += 1
        m_start = f"_paste_s_{self._paste_seq}"
        m_end = f"_paste_e_{self._paste_seq}"
        self.text.mark_set(m_start, start_idx)
        self.text.mark_gravity(m_start, tk.LEFT)
        self.text.mark_set(m_end, end_idx)
        self.text.mark_gravity(m_end, tk.LEFT)
        self._paste_stack = [(m_start, m_end, pasted_text)]
    def _clear_paste_stack(self):
        for entry in getattr(self, "_paste_stack", []):
            m_start, m_end = entry[0], entry[1]
            try:
                self.text.mark_unset(m_start)
                self.text.mark_unset(m_end)
            except tk.TclError:
                pass

    def _push_undo_checkpoint(self, reason="copy"):
        try:
            self.text.edit_separator()
        except tk.TclError:
            pass
        snapshot = self.text.get("1.0", "end-1c")
        if not self._undo_checkpoints or self._undo_checkpoints[-1]["text"] != snapshot:
            self._undo_checkpoints.append({
                "reason": reason,
                "text": snapshot,
                "insert": self.text.index("insert"),
            })

    def _undo_checkpointed(self, key_label="Ctrl+Z"):
        if self.file_locked:
            return

        last_out = getattr(self, "_last_output_undo", None)
        if last_out is None:
            return
        self._last_output_undo = None

        replaced_text = last_out["replaced_text"]
        try:
            start = self.text.index("_undo_start") if "_undo_start" in self.text.mark_names() else last_out["start"]
            end = self.text.index("_undo_end") if "_undo_end" in self.text.mark_names() else last_out["end"]
            if self.text.compare(start, "<", end) and self.text.get(start, end) == last_out["inserted_text"]:
                self.text.delete(start, end)
                if replaced_text:
                    self.text.insert(start, replaced_text)
                self.text.mark_set("insert", start)
                self.text.edit_separator()
                self._clear_protected_highlight()
                self._on_content_changed()
                self._update_cursor_status()
            for m in ("_undo_start", "_undo_end"):
                try:
                    self.text.mark_unset(m)
                except tk.TclError:
                    pass
        except tk.TclError:
            pass

    def _selection_counts_text(self):
        if getattr(self, "_select_all_count_suppressed", False):
            return ""
        rng = self._get_active_protected_range()
        if rng:
            start, end = rng
        elif self.text.tag_ranges("sel"):
            start, end = self.text.index(tk.SEL_FIRST), self.text.index(tk.SEL_LAST)
        else:
            return ""
        if self.text.compare(start, ">=", end):
            return ""
        try:
            chars = self.text.count(start, end, "chars")
            char_count = chars[0] if chars else 0
        except tk.TclError:
            return ""
        if not char_count:
            return ""
        return f"Sel: {min(char_count, 99)}"

    def _update_cursor_status(self):
        try:
            label = self._selection_counts_text()
            if label == getattr(self, "_last_status_right_label", None):
                return
            self._last_status_right_label = label
            s = self.skin
            fg = s["accent"] if label else s["text_fg"]
            if label:
                if not self.status_right.winfo_ismapped():
                    self.status_right.pack(side=tk.RIGHT, padx=10)
                self.status_right.config(
                    text=label,
                    fg=fg,
                    bg=s["bg_panel"],
                    bd=0,
                    highlightthickness=0,
                    relief=tk.FLAT,
                )
            else:
                if self.status_right.winfo_ismapped():
                    self.status_right.pack_forget()
        except Exception:
            pass

    def _on_text_yscroll(self, first, last):
        self.v_scroll.set(first, last)
        self._schedule_gutter_redraw()

    def _on_scrollbar_y(self, *args):
        self.text.yview(*args)
        self._schedule_gutter_redraw()

    def _on_text_mousewheel(self, event):
        delta = getattr(event, "delta", 0)
        if not delta:
            return "break"
        exact_units = (-delta / 120.0) * 3.0 * (4.0 / 3.0)
        carry = getattr(self, "_wheel_carry", 0.0) + exact_units
        steps = int(carry)
        self._wheel_carry = carry - steps
        if steps:
            self.text.yview_scroll(steps, "units")
        self.root.after_idle(self._redraw_gutter)
        return "break"

    def _on_jump_marked_next(self, _event=None):
        if self.root.focus_displayof() is None:
            return
        self.jump_to_marked_line(1)
        return "break"

    def _on_jump_marked_prev(self, _event=None):
        if self.root.focus_displayof() is None:
            return
        self.jump_to_marked_line(-1)
        return "break"

    def jump_to_marked_line(self, direction=1):
        total_lines = int(self.text.index("end-1c").split(".")[0])
        marks = sorted(ln for ln in self.marked_lines if 1 <= ln <= total_lines)
        if not marks and self.file_locked and self.current_file:
            cached = self.locked_markers.get(self._lock_key(self.current_file), [])
            marks = sorted(ln for ln in cached if 1 <= ln <= total_lines)
            if marks:
                self.marked_lines.update(marks)
        if not marks:
            return
        cur = int(self.text.index("insert").split(".")[0])
        if direction >= 0:
            candidates = [ln for ln in marks if ln > cur]
            target = candidates[0] if candidates else marks[0]
        else:
            candidates = [ln for ln in marks if ln < cur]
            target = candidates[-1] if candidates else marks[-1]
        self.jump_to_line(target)

    def _schedule_gutter_redraw(self):
        if getattr(self, "_gutter_job", None) is not None:
            return
        self._gutter_job = self.root.after_idle(self._flush_gutter_redraw)

    def _flush_gutter_redraw(self):
        self._gutter_job = None
        self._redraw_gutter()


    def _stop_bear_gif(self, clear_cache=False):
        if self._bear_gif_job is not None:
            try:
                self.root.after_cancel(self._bear_gif_job)
            except Exception:
                pass
            self._bear_gif_job = None
        if clear_cache:
            self._bear_gif_frames = []
            self._bear_gif_delays = []
            self._bear_gif_index = 0

    def _find_asset(self, filenames):
        for filename in filenames:
            candidates = [
                os.path.join(self.res_dir, filename),
                os.path.join(self.app_dir, filename),
                os.path.join(self.app_dir, "dist", filename),
                os.path.join(os.path.dirname(self.app_dir), filename),
            ]
            found = next((p for p in candidates if os.path.isfile(p)), None)
            if found:
                return found
        return None

    def _load_gif_frames(self, path, target_size):
        frames = []
        delays = []
        if HAS_PIL:
            try:
                with Image.open(path) as im:
                    n_frames = getattr(im, "n_frames", 1)
                    for i in range(n_frames):
                        im.seek(i)
                        frame = im.convert("RGBA").copy()
                        frame.thumbnail((target_size, target_size), Image.Resampling.LANCZOS)
                        frames.append(ImageTk.PhotoImage(frame))
                        delays.append(max(20, int(im.info.get("duration", 90))))
                return frames, delays
            except Exception:
                frames = []
                delays = []

        idx = 0
        while True:
            try:
                photo = tk.PhotoImage(file=path, format=f"gif -index {idx}")
            except tk.TclError:
                break
            factor = max(1, photo.width() // target_size)
            if factor > 1:
                photo = photo.subsample(factor, factor)
            frames.append(photo)
            delays.append(90)
            idx += 1
        return frames, delays

    def _tick_bear_gif(self):
        self._bear_gif_job = None
        if not self._bear_gif_frames:
            return
        self._bear_gif_index = (self._bear_gif_index + 1) % len(self._bear_gif_frames)
        if self.bear_toggle_on:
            try:
                self.floating_bear.configure(image=self._bear_gif_frames[self._bear_gif_index], text="")
            except Exception:
                return
        delay = self._bear_gif_delays[self._bear_gif_index] if self._bear_gif_delays else 90
        if len(self._bear_gif_frames) > 1:
            self._bear_gif_job = self.root.after(delay, self._tick_bear_gif)

    def _load_bear_image(self):
        self._stop_bear_gif()
        filenames = ["Bear.gif"]
        target_size = 180

        path = self._find_asset(filenames)
        if not path:
            return None

        if path.lower().endswith(".gif"):
            frames, delays = self._load_gif_frames(path, target_size)
            if frames:
                self._bear_gif_frames = frames
                self._bear_gif_delays = delays
                self._bear_gif_index = 0
                if len(frames) > 1:
                    self._bear_gif_job = self.root.after(delays[0], self._tick_bear_gif)
                return frames[0]
            return None

        try:
            if HAS_PIL:
                img = Image.open(path).convert("RGBA")
                img.thumbnail((target_size, target_size), Image.Resampling.LANCZOS)
                return ImageTk.PhotoImage(img)
            img = tk.PhotoImage(file=path)
            factor = max(1, img.width() // target_size)
            return img.subsample(factor, factor)
        except Exception:
            return None

    def set_bear_image_mode(self, mode):
        self.bear_img_mode = mode
        photo = self._load_bear_image()
        if photo is not None:
            self._bear_btn_icon = photo
            self.floating_bear.configure(image=self._bear_btn_icon, text="", width=0, height=0)
        else:
            s = self.skin
            self.floating_bear.configure(
                image="",
                text="BEAR",
                fg=s["accent"],
                bg=s["bg_panel"],
                font=self.ui_font_bold,
                padx=8,
                pady=6,
            )
        if self.bear_toggle_on:
            self.floating_bear.place(relx=1.0, x=-34, y=10, anchor="ne")
            self.floating_bear.lift()
        self._save_settings()

    def cycle_bear_image(self):
        self.set_bear_image_mode("bear_gif")

    def _show_bear_menu(self):
        menu = tk.Menu(self.root, tearoff=0)
        menu.add_command(label="Reload Bear GIF", command=lambda: self.set_bear_image_mode("bear_gif"))
        menu.add_separator()
        menu.add_command(label="Hide Bear", command=self._toggle_bear_in_editor)
        x = self.floating_bear.winfo_rootx()
        y = self.floating_bear.winfo_rooty() + self.floating_bear.winfo_height()
        try:
            menu.tk_popup(x, y)
        finally:
            try:
                menu.grab_release()
            except Exception:
                pass

    def _toggle_bear_in_editor(self):
        self.bear_toggle_on = not self.bear_toggle_on
        if self.bear_toggle_on:
            self.bear_toggle_btn.configure(text="Bear: ON")
            if self._bear_gif_frames:
                frame = self._bear_gif_frames[self._bear_gif_index % len(self._bear_gif_frames)]
                self._bear_btn_icon = frame
                self.floating_bear.configure(image=frame, text="", width=0, height=0)
                self.floating_bear.place(relx=1.0, x=-34, y=10, anchor="ne")
                self.floating_bear.lift()
                if self._bear_gif_job is None and len(self._bear_gif_frames) > 1:
                    delay = self._bear_gif_delays[self._bear_gif_index] if self._bear_gif_delays else 90
                    self._bear_gif_job = self.root.after(delay, self._tick_bear_gif)
            else:
                self.set_bear_image_mode(self.bear_img_mode)
        else:
            self.bear_toggle_btn.configure(text="Bear: OFF")
            self.floating_bear.place_forget()
        self._save_settings()

    def _on_bear_left_click(self, _event=None):
        self._focus_lost_at = 0.0
        self._refocus_pending = False
        if not self._is_window_active():
            self._bring_to_front()
        if self.search_bar.winfo_ismapped():
            self.search_entry.focus_set()
            self.search_entry.icursor(tk.END)
            self.search_entry.select_range(0, tk.END)
            return "break"
        self._open_search_bar_internal()
        return "break"


    def _on_bear_press_capture(self, event=None):
        return self._focus_editor_only(event)

    def _focus_editor_only(self, _event=None):
        self._focus_lost_at = 0.0
        self._refocus_pending = False

        prev_pos = self.text.index("insert")
        prev_prot = self.protected_range
        saved_protected = self.protected_range
        matches = list(self.search_matches)
        if matches:
            idx = self.current_match_idx if 0 <= self.current_match_idx < len(matches) else 0
            target_match = matches[idx]
            self._last_search_match = target_match
        else:
            target_match = getattr(self, "_last_search_match", None)

        if self.search_bar.winfo_ismapped() and self.root.focus_displayof() is None:
            self.hide_search(restore_text_focus=False, clear_tags=False)
        if self.goto_bar.winfo_ismapped() and self.root.focus_displayof() is None:
            self.hide_goto(restore_text_focus=False)
        self.text.tag_remove("search_hit", "1.0", tk.END)
        self.text.tag_remove("search_active", "1.0", tk.END)
        self.search_matches = []
        self.current_match_idx = -1

        self.text.focus_set()

        if saved_protected:
            self._apply_protected_range(*saved_protected)
            self.text.mark_set("insert", saved_protected[1])
            self.text.see(saved_protected[0])
            self.root.after_idle(self._reapply_protected_highlight)
        elif target_match:
            start, end = target_match
            self._clear_protected_highlight()
            self._apply_protected_range(start, end)
            self.text.mark_set("insert", end)
            self.text.see(start)
            self.root.after_idle(self._reapply_protected_highlight)

        if self.text.index("insert") != prev_pos or prev_prot != self.protected_range:
            self._bear_return_target = (prev_pos, prev_prot, self.text.yview()[0])
        return "break"

    def _record_bear_breadcrumb(self, index, protected_range=None, yview_frac=None):
        try:
            pos = self.text.index(index)
        except tk.TclError:
            return
        if pos == "1.0" and not self.text.get("1.0", "1.end").strip():
            return
        self._bear_return_target = (pos, protected_range, yview_frac)
        self._bear_breadcrumb_pos = pos
        self._bear_breadcrumb_phase = False
        self._draw_bear_breadcrumb()

    def _clear_bear_breadcrumb(self):
        if self._bear_breadcrumb_job is not None:
            try:
                self.root.after_cancel(self._bear_breadcrumb_job)
            except Exception:
                pass
            self._bear_breadcrumb_job = None
        self._bear_breadcrumb_pos = None
        self._bear_breadcrumb_phase = False
        try:
            self.bg_canvas.delete("bear_breadcrumb")
            self.text.tag_remove("bear_breadcrumb_dot", "1.0", tk.END)
        except tk.TclError:
            pass

    def _start_bear_breadcrumb_blink(self):
        if self._bear_breadcrumb_job is not None:
            try:
                self.root.after_cancel(self._bear_breadcrumb_job)
            except Exception:
                pass
            self._bear_breadcrumb_job = None
        self._draw_bear_breadcrumb()
        self._bear_breadcrumb_job = self.root.after(420, self._tick_bear_breadcrumb)

    def _tick_bear_breadcrumb(self):
        self._bear_breadcrumb_job = None
        if not self._bear_breadcrumb_pos:
            return
        self._bear_breadcrumb_phase = not self._bear_breadcrumb_phase
        self._draw_bear_breadcrumb()
        self._bear_breadcrumb_job = self.root.after(420, self._tick_bear_breadcrumb)

    def _draw_bear_breadcrumb(self):
        try:
            self.bg_canvas.delete("bear_breadcrumb")
            self.text.tag_remove("bear_breadcrumb_dot", "1.0", tk.END)
        except tk.TclError:
            pass
        return

    def _push_bear_return_checkpoint(self):
        prev_y = self.text.yview()[0]
        prev_insert = self.text.index("insert")
        self._last_click_return = (prev_insert, self.protected_range, prev_y)
        self._record_bear_breadcrumb(
            prev_insert,
            protected_range=self.protected_range,
            yview_frac=prev_y,
        )

    def return_to_last_click(self):
        target_state = self._last_click_return or self._bear_return_target
        self._last_click_return = None
        self._bear_return_target = None
        self._clear_bear_breadcrumb()
        if self.search_bar.winfo_ismapped():
            self.hide_search(restore_text_focus=False, clear_tags=True)
        if not target_state:
            self.text.focus_set()
            return "break"
        target, saved, prev_y = (target_state + (None,))[:3]
        try:
            self.text.mark_set("insert", target)
        except tk.TclError:
            self.text.focus_set()
            return "break"
        self._clear_protected_highlight()
        if saved:
            self._apply_protected_range(*saved)
        self.text.see(target)
        if prev_y is not None:
            self.text.yview_moveto(prev_y)
            self.root.after_idle(
                lambda y=prev_y: (self.text.yview_moveto(y), self._redraw_gutter())
            )
        self.text.focus_set()
        self._force_win32_text_focus()
        self._redraw_gutter()
        self._update_cursor_status()
        return "break"

    def _bear_return_to_previous(self, _event=None):
        return self.return_to_last_click()

    def _on_bear_right_click(self, event=None):
        now = time.monotonic()
        if now - getattr(self, "_last_cube_click_at", 0.0) < 0.18:
            return "break"
        self._last_cube_click_at = now
        self._snapshot_current_tab()
        active_slot = self._cube_slots.setdefault(getattr(self, "_active_cube", "cube1"), {})
        active_slot.update({
            "tabs": [t.get("path") for t in self.doc_tabs if t.get("path")],
            "active": self.current_file,
            "protected": self.protected_range,
            "yview": self.text.yview()[0],
            "insert": self.text.index("insert"),
            "spawned": True,
        })
        self._sync_multifile_visibility()

        slot1 = self._cube_slots.setdefault("cube1", {})
        slot2 = self._cube_slots.setdefault("cube2", {})
        slot1["spawned"] = True
        if not slot2.get("spawned"):
            self._cube_slots["cube2"] = {
                "tabs": [self.current_file] if self.current_file else [],
                "active": self.current_file,
                "protected": self.protected_range,
                "yview": self.text.yview()[0],
                "insert": self.text.index("insert"),
                "spawned": True,
            }
            if self.current_file:
                owners = getattr(self, "_cube_owners", None)
                if owners is None:
                    owners = {}
                    self._cube_owners = owners
                owners.setdefault(os.path.normcase(os.path.abspath(self.current_file)), "cube2")
            target = "cube2"
        else:
            target = "cube1" if self._active_cube == "cube2" else "cube2"

        self._cube_state = "cube2_active" if target == "cube2" else "cube1_multi"
        self._restore_cube_slot(target)
        self._tab_highlight_on = True
        self.root.after_idle(self._rebuild_tab_bar)
        return "break"

    def _cube_status(self, msg):
        return

    def _ensure_cube2_row(self):
        bar = getattr(self, "cube2_tab_bar", None)
        if bar is not None and bar.winfo_exists():
            if bar.winfo_ismapped():
                bar.pack_forget()
            bar.destroy()
        self.cube2_tab_bar = None
        self.cube2_row_lbl = None

    def _sync_cube2_row(self):
        self._ensure_cube2_row()
        if getattr(self, "tab_bar", None) and self.tab_bar.winfo_exists() and hasattr(self, "_rebuild_tab_bar"):
            self._rebuild_tab_bar()

    def _restore_cube_slot(self, cube_name):
        slot = dict(self._cube_slots[cube_name])
        self._active_cube = cube_name
        if slot.get("active") and slot["active"] != self.current_file and os.path.isfile(slot["active"]):
            self.load_file(slot["active"])
        self._clear_protected_highlight()
        if slot.get("protected"):
            self._apply_protected_range(*slot["protected"])
        if slot.get("insert"):
            try:
                self.text.mark_set("insert", slot["insert"])
            except tk.TclError:
                pass
        self.text.yview_moveto(slot.get("yview", 0.0))
        self._sync_cube2_row()
        self._refresh_cube_indicator_styles()
        if hasattr(self, "_apply_core_theme_colors"):
            self._apply_core_theme_colors()
        self._sync_bg_canvas()
        self._redraw_gutter()
        self._update_cursor_status()

    def _on_workspace_right_click(self, event):
        if event.widget is getattr(self, "floating_bear", None):
            return self.return_to_last_click()
        return "break"

    def _line_from_gutter_y(self, y):
        idx = self.text.index(f"@5,{max(0, y)}")
        return int(idx.split(".")[0])

    def _on_gutter_click(self, event):
        line_num = self._line_from_gutter_y(event.y)
        if line_num in self.marked_lines:
            self.marked_lines.remove(line_num)
        else:
            self.marked_lines.add(line_num)
            self.marker_anchor = line_num
        self._sync_locked_markers_cache()
        self._redraw_gutter()
        return "break"

    def _on_gutter_shift_click(self, event):
        target = self._line_from_gutter_y(event.y)
        anchor = self.marker_anchor or int(self.text.index("insert").split(".")[0])
        lo, hi = sorted((anchor, target))
        total_lines = int(self.text.index("end-1c").split(".")[0])
        hi = min(hi, total_lines)
        self.marked_lines.update(range(lo, hi + 1))
        self.marker_anchor = target
        self._sync_locked_markers_cache()
        self._redraw_gutter()
        return "break"

    def _markers_locked(self):
        if not self.file_locked or not self.current_file:
            return False
        return self._lock_key(self.current_file) in self.locked_markers

    def _can_remove_markers(self):
        return not self._markers_locked()

    def _toggle_marker_at_cursor(self):
        line_num = int(self.text.index("insert").split(".")[0])
        if line_num in self.marked_lines:
            if not self._can_remove_markers():
                return
            self.marked_lines.remove(line_num)
        else:
            self.marked_lines.add(line_num)
            self.marker_anchor = line_num
        self._sync_locked_markers_cache()
        self._redraw_gutter()

    def _mark_range_to_cursor(self):
        if self._markers_locked():
            return
        cur = int(self.text.index("insert").split(".")[0])
        anchor = self.marker_anchor if self.marker_anchor else 1
        lo, hi = sorted((anchor, cur))
        total_lines = int(self.text.index("end-1c").split(".")[0])
        self.marked_lines.update(range(max(1, lo), min(total_lines, hi) + 1))
        self._redraw_gutter()

    def keep_lines_up_to_cursor_and_mark_rest(self, end_line=5000):
        if self._markers_locked():
            return
        cur = int(self.text.index("insert").split(".")[0])
        total_lines = int(self.text.index("end-1c").split(".")[0])
        start = min(cur + 1, total_lines)
        stop = min(end_line, total_lines)
        if start <= stop:
            self.marked_lines.update(range(start, stop + 1))
            self.marker_anchor = cur
            self._redraw_gutter()

    def _refresh_marker_tags(self):
        total_lines = int(self.text.index("end-1c").split(".")[0])
        valid = {ln for ln in self.marked_lines if 1 <= ln <= total_lines}
        self.marked_lines = valid
        prev = getattr(self, "_applied_marker_lines", set())
        if valid == prev:
            return
        for ln in prev - valid:
            self.text.tag_remove("marked_line", f"{ln}.0", f"{ln}.end+1c")
        for ln in valid - prev:
            self.text.tag_add("marked_line", f"{ln}.0", f"{ln}.end+1c")
        self._applied_marker_lines = set(valid)
        self.text.tag_lower("marked_line")

    def _sync_locked_markers_cache(self):
        if not self.current_file:
            return
        key = self._lock_key(self.current_file)
        if key in self.locked_files:
            if self.marked_lines:
                self.locked_markers[key] = sorted(self.marked_lines)
            else:
                self.locked_markers.pop(key, None)
            self._save_settings()

    def _redraw_gutter(self):
        s = self.skin
        self.gutter.delete("all")
        total_lines = int(self.text.index("end-1c").split(".")[0])
        first_visible = int(self.text.index("@0,0").split(".")[0])
        last_visible = int(self.text.index(f"@0,{self.text.winfo_height()}").split(".")[0])
        saved_len = len(self.saved_lines)
        for line_num in range(first_visible, min(last_visible + 1, total_lines + 1)):
            dline = self.text.dlineinfo(f"{line_num}.0")
            if dline is None:
                continue
            y, h = dline[1], dline[3]
            idx = line_num - 1
            if idx >= saved_len or self.text.get(f"{line_num}.0", f"{line_num}.end") != self.saved_lines[idx]:
                self.gutter.create_rectangle(0, y + 1, 3, y + h - 1, fill=s["accent"], outline="")
            is_marked = line_num in self.marked_lines
            if is_marked:
                self.gutter.create_rectangle(6, y + 2, 10, y + h - 2, fill=s["accent"], outline="")
                self.gutter.create_oval(14, y + h // 2 - 3, 20, y + h // 2 + 3, fill=s["accent"], outline="")
            self.gutter.create_text(58, y + h // 2, text=str(line_num), anchor="e", fill=s["accent"] if is_marked else s["muted_fg"], font=self.gutter_font)
        self._refresh_marker_tags()
        self._draw_bear_breadcrumb()

    def _on_root_paste(self, event=None):
        if self.search_bar.winfo_ismapped() and event and event.widget is not self.text:
            self.search_entry.focus_force()
            return self._on_search_paste(event)
        if event and event.widget is self.text:
            if self._get_active_protected_range() or self.text.tag_ranges("sel"):
                return self._paste_replace_protected(event)

    def _get_clipboard_text_safe(self):
        for _ in range(5):
            try:
                clip = self.root.clipboard_get()
                if clip:
                    self._last_clipboard = clip
                    return clip
            except tk.TclError:
                time.sleep(0.015)
        return self._last_clipboard

    def _on_search_paste(self, _event=None):
        clip = self._get_clipboard_text_safe()
        if not clip:
            return "break"
        clip = clip.replace("\r\n", "\n")
        current = self.search_var.get()
        if self.search_entry.selection_present():
            s_first, s_last = self.search_entry.index(tk.SEL_FIRST), self.search_entry.index(tk.SEL_LAST)
            new_query = current[:s_first] + clip + current[s_last:]
            ins = s_first
        else:
            ins = self.search_entry.index(tk.INSERT)
            new_query = current[:ins] + clip + current[ins:]
        if getattr(self, "_search_debounce_job", None) is not None:
            try:
                self.root.after_cancel(self._search_debounce_job)
            except Exception:
                pass
            self._search_debounce_job = None
        self._last_search_match = None
        self.search_var.set(new_query)
        self.search_entry.icursor(ins + len(clip))
        self.update_search_matches()
        return "break"

    def _on_search_return(self, _event=None):
        if not self.search_matches:
            return "break"
        if len(self.search_matches) == 1:
            self._activate_unique_search_result()
            return "break"
        start, end = self.search_matches[self.current_match_idx]
        self.hide_search(restore_text_focus=False, clear_tags=False)
        self.text.focus_set()
        self._apply_protected_range(start, end)
        self.text.mark_set("insert", end)
        self.text.see(start)
        return "break"

    def _activate_unique_search_result(self):
        if len(self.search_matches) != 1:
            return
        start, end = self.search_matches[0]
        self._clear_protected_highlight()
        self.hide_search(restore_text_focus=False)
        self.search_matches = []
        self.current_match_idx = -1
        self.text.focus_set()
        self._apply_protected_range(start, end)
        self.text.mark_set("insert", end)
        self.text.see(start)
        self._update_cursor_status()
        self._redraw_gutter()

    def _open_search_for_lock(self):
        self._lock_search_job = None
        if not self.file_locked:
            return
        if not self.search_bar.winfo_ismapped():
            self._search_opened_at = time.monotonic() + 0.5
            self._open_search_bar_internal()
            self._search_opened_at = time.monotonic() + 0.5
            self.root.after_idle(self.search_entry.focus_force)

    def toggle_search(self):
        if self.search_bar.winfo_ismapped():
            self.hide_search()
            return "break"
        return self._open_search_bar_internal()

    def _open_search_bar_internal(self):
        if not self.search_bar.winfo_ismapped():
            self._push_bear_return_checkpoint()
        self.hide_goto(restore_text_focus=False)
        self.text.tag_remove("search_hit", "1.0", tk.END)
        self.text.tag_remove("search_active", "1.0", tk.END)
        self.search_matches = []
        self.current_match_idx = -1

        saved_query = getattr(self, "_saved_search_query", "")
        if not self.search_var.get().strip() and saved_query:
            self.search_var.set(saved_query)

        deadline = max(getattr(self, "_search_opened_at", 0.0), time.monotonic() + 0.25)
        self._search_opened_at = deadline
        self.search_entry.configure(state=tk.NORMAL)
        self.search_bar.pack_forget()
        self.search_border.pack_forget()
        self._search_opened_at = deadline
        self.search_bar.pack(side=tk.TOP, fill=tk.X, after=self.top_bar)
        self.search_border.pack(side=tk.TOP, fill=tk.X, after=self.search_bar)
        self.search_bar.update_idletasks()
        self.search_entry.focus_set()
        self.search_entry.icursor(tk.END)
        self.search_entry.select_range(0, tk.END)

        try:
            self.update_search_matches()
            saved_idx = getattr(self, "_saved_search_idx", -1)
            if self.search_matches and saved_idx >= 0:
                target = min(saved_idx, len(self.search_matches) - 1)
                self.current_match_idx = target
                self._highlight_active_match()
                self._update_search_counter_label()
        except Exception:
            pass
        return "break"

    def _on_ctrl_f(self, _event=None):
        if getattr(self, "_ctrl_f_guard", False):
            return "break"
        self._ctrl_f_guard = True
        self.root.after_idle(lambda: setattr(self, "_ctrl_f_guard", False))
        if self.search_bar.winfo_ismapped():
            self.hide_search(restore_text_focus=True, clear_tags=True)
            return "break"
        if not self._is_window_active():
            self.root.deiconify()
            self.root.lift()
        self._open_search_bar_internal()
        return "break"

    def _on_ctrl_key_fallback(self, event):
        sym = (event.keysym or "").lower()
        if sym == "f" or getattr(event, "keycode", 0) == 70:
            return "break"
    def _find_allaround_matches(self, query, max_matches=2000, time_budget_sec=0.08):
        raw = self.text.get("1.0", "end-1c")
        if not raw or not query:
            return [], False

        norm_chars = []
        index_map = []
        line = 1
        col = 0
        in_ws = False

        for ch in raw:
            if ch.isspace():
                if not in_ws:
                    norm_chars.append(" ")
                    index_map.append(f"{line}.{col}")
                    in_ws = True
            else:
                norm_chars.append(ch)
                index_map.append(f"{line}.{col}")
                in_ws = False

            if ch == "\n":
                line += 1
                col = 0
            else:
                col += 1

        norm_text = "".join(norm_chars)
        norm_query = re.sub(r"\s+", " ", query).strip()
        if not norm_query:
            return [], False

        pattern = re.compile(re.escape(norm_query), re.IGNORECASE)
        matches = []
        deadline = time.monotonic() + time_budget_sec
        capped = False
        end_clamp = self.text.index("end-1c")

        for i, m in enumerate(pattern.finditer(norm_text)):
            if (i & 63) == 0 and time.monotonic() > deadline:
                capped = True
                break
            start_i, end_i = m.start(), m.end()
            if start_i >= len(index_map):
                break
            start_tk = index_map[start_i]
            if end_i < len(index_map):
                end_tk = index_map[end_i]
            else:
                end_tk = end_clamp
            if self.text.compare(start_tk, ">=", end_tk):
                end_tk = end_clamp
            matches.append((start_tk, end_tk))
            if len(matches) >= max_matches:
                capped = True
                break

        return matches, capped

    def _schedule_search_update(self, delay_ms=140):
        if getattr(self, "_search_debounce_job", None) is not None:
            try:
                self.root.after_cancel(self._search_debounce_job)
            except Exception:
                pass
            self._search_debounce_job = None
        self._search_debounce_job = self.root.after(delay_ms, self.update_search_matches)

    def update_search_matches(self):
        self._search_debounce_job = None
        self._search_gen = getattr(self, "_search_gen", 0) + 1
        gen = self._search_gen
        s = self.skin
        if self.protected_range:
            self._clear_protected_highlight()
        self.text.tag_remove("search_hit", "1.0", tk.END)
        self.text.tag_remove("search_active", "1.0", tk.END)
        
        self.search_matches = []
        self.current_match_idx = -1
        self._search_capped = False
        if not self.search_bar.winfo_ismapped():
            return
        query = self.search_var.get()
        if not query:
            self.search_count_lbl.config(text="0 matches")
            return
        max_matches = 2000
        capped = False
        self.search_matches, capped = self._find_allaround_matches(
            query, max_matches=max_matches, time_budget_sec=0.08
        )
        for pos, end_pos in self.search_matches:
            self.text.tag_add("search_hit", pos, end_pos)

        if gen != self._search_gen:
            return
        count = len(self.search_matches)
        self._search_capped = bool(capped or count >= max_matches)
        suffix = "+" if self._search_capped else ""
        is_multi = count > 1 or bool(suffix)
        if count == 0:
            self.search_count_lbl.config(text="0 matches")
        elif count == 1 and not suffix:
            self.search_count_lbl.config(text="1 match")
        else:
            cur = max(1, self.current_match_idx + 1)
            self.search_count_lbl.config(text=f"{cur} / {count}{suffix} matches")
        core_key = self._active_core_key() if hasattr(self, "_active_core_key") else getattr(self, "_active_cube", "cube1")
        lit_hex, dim_hex = self.CORE_COLORS.get(core_key, (s["highlight_bg"], s["highlight_fg"]))
        accent_hex = s.get("accent", lit_hex)
        self.text.tag_configure("search_hit", background=s["search_hit_bg"], foreground=s["search_hit_fg"], underline=0)
        active_bg, active_fg = (s["search_active_bg"], s["search_active_fg"]) if core_key == "cube1" else (lit_hex, dim_hex)
        self.text.tag_configure("search_active", background=active_bg, foreground=active_fg, underline=0)
        self.text.tag_lower("search_hit")
        self.text.tag_lower("search_active")
        self.text.tag_lower("marked_line")
        self.text.tag_configure("search_mismatch_bright", **UNIVERSAL_SEARCH_MISMATCH["bright_red_violet"])
        self.text.tag_configure("search_mismatch_dim", **UNIVERSAL_SEARCH_MISMATCH["frog_green_dim"])
        self.text.tag_raise("search_mismatch_bright")
        self.text.tag_raise("search_mismatch_dim")
        self.text.tag_raise("protected_hl")
        if self.search_matches:
            if self.current_match_idx < 0:
                self.current_match_idx = 0
            self._highlight_active_match()

    def _update_search_counter_label(self):
        count = len(self.search_matches)
        suffix = "+" if getattr(self, "_search_capped", False) else ""
        if count == 0:
            self.search_count_lbl.config(text="0 matches")
        elif count == 1 and not suffix:
            self.search_count_lbl.config(text="1 match")
        else:
            cur = (self.current_match_idx % count) + 1 if self.current_match_idx >= 0 else 1
            self.search_count_lbl.config(text=f"{cur}/{count}{suffix}")

    def _highlight_active_match(self):
        self.text.tag_remove("search_active", "1.0", tk.END)
        if 0 <= self.current_match_idx < len(self.search_matches):
            pos, end_pos = self.search_matches[self.current_match_idx]
            target_line = int(pos.split(".")[0])
            total_lines = max(1, int(self.text.index("end-1c").split(".")[0]))
            line_h = max(1, self.text.dlineinfo("1.0")[3] if self.text.dlineinfo("1.0") else 18)
            vis_lines = max(1, self.text.winfo_height() // line_h)
            pad = min(2, max(0, (vis_lines - 1) // 2))
            top_line = max(1, min(target_line - pad, max(1, total_lines - vis_lines + 1)))
            self.text.yview_moveto((top_line - 1) / total_lines)
            self.text.see(pos)
            self.text.mark_set("insert", end_pos)
            self._clear_protected_highlight()
            self.text.tag_add("search_active", pos, end_pos)
            self.text.tag_raise("search_active")
            self._update_search_counter_label()
            self._schedule_gutter_redraw()

    def next_match(self):
        if not self.search_matches and self.search_var.get().strip():
            self.update_search_matches()
            return
        if self.search_matches:
            self.current_match_idx = (self.current_match_idx + 1) % len(self.search_matches)
            self._highlight_active_match()

    def prev_match(self):
        if not self.search_matches and self.search_var.get().strip():
            self.update_search_matches()
            return
        if self.search_matches:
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
        self._bear_return_target = (
            self.text.index("insert"),
            self.protected_range,
            self.text.yview()[0],
        )
        total_lines = int(self.text.index("end-1c").split(".")[0])
        target = max(1, min(line_num, total_lines))
        idx = f"{target}.0"
        self.text.mark_set("insert", idx)
        self.root.update_idletasks()
        self.text.yview_moveto(max(0.0, (target - 3) / max(1, total_lines)))
        self.text.see(idx)
        self._redraw_gutter()
        self._update_cursor_status()

    def _set_saved_snapshot(self):
        self.saved_lines = self.text.get("1.0", "end-1c").split("\n")

    def _has_unsaved_changes(self):
        return self.text.get("1.0", "end-1c").split("\n") != self.saved_lines

    def _on_content_changed(self):
        self._update_title()
        self._redraw_gutter()
    @staticmethod
    def _shorten_filename(name, max_len=33):
        if not name or len(name) <= max_len:
            return name
        root, ext = os.path.splitext(name)
        if ext and len(ext) < max_len - 4:
            keep = max_len - len(ext) - 1
            head = max(4, (keep * 2) // 3)
            tail = max(2, keep - head)
            if len(root) > head + tail:
                return f"{root[:head]}\u2026{root[-tail:]}{ext}"
        keep = max_len - 1
        head = keep // 2
        tail = keep - head
        return f"{name[:head]}\u2026{name[-tail:]}"

    def _update_title(self):
        self.root.title("")
        self.title_lbl.config(text="")
        self.status_left.config(text="")

    def _prune_backups(self, keep=40):
        old_backups = sorted(glob.glob(os.path.join(self.backup_dir, "*.bak")), key=os.path.getmtime)[:-keep]
        for old_bak in old_backups:
            try:
                os.remove(old_bak)
            except Exception:
                pass

    def _write_backup_text(self, content, tag="onsave"):
        if not self.current_file:
            return
        base = os.path.basename(self.current_file)
        if base.lower() == "readme.md":
            return
        try:
            stamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
            bak_path = os.path.join(self.backup_dir, f"{base}.{stamp}_{tag}.bak")
            with open(bak_path, "w", encoding="utf-8") as dst:
                dst.write(content)
            self._prune_backups()
        except Exception:
            pass

    def open_file_dialog(self):
        path = filedialog.askopenfilename(title="Open File", filetypes=[("All Files", "*.*"), ("Lua & Text Files", "*.lua *.toc *.txt *.xml")])
        if path:
            self.load_file(path)

    def save_as_file(self):
        initial_name = os.path.basename(self.current_file) if self.current_file else ""
        initial_dir = os.path.dirname(self.current_file) if self.current_file else self.app_dir
        path = filedialog.asksaveasfilename(title="Save As", initialdir=initial_dir, initialfile=initial_name, filetypes=[("All Files", "*.*"), ("Lua Files", "*.lua"), ("Text Files", "*.txt")])
        if not path:
            return
        self.current_file = os.path.abspath(path)
        self.save_file(silent=False)

    def load_file(self, filepath):
        target_cube = getattr(self, "_active_cube", "cube1")
        if getattr(self, "_startup_complete", False) and not getattr(self, "_cube_choice_confirmed", False):
            self._last_open_gate_status = "blocked_no_core"
            self._cube_debug_log("OPEN_GATE", f"blocked file={os.path.basename(filepath)}")
            return
        self._last_open_gate_status = f"opened_{target_cube}"
        self._cube_debug_log("OPEN_GATE", f"allowed cube={target_cube} file={os.path.basename(filepath)}")
        if self.current_file and self._has_unsaved_changes():
            self.save_file(silent=True)
        try:
            with open(filepath, "r", encoding="utf-8", errors="replace") as f:
                content = f.read()
        except Exception as exc:
            messagebox.showerror("Open Error", f"Could not open file:\n{exc}")
            return
        abs_path = os.path.abspath(filepath)
        norm_path = os.path.normcase(abs_path)
        active_cube = getattr(self, "_active_cube", "cube1")
        owners = getattr(self, "_cube_owners", None)
        if owners is None:
            owners = {}
            self._cube_owners = owners
        assigned_cube = active_cube
        if assigned_cube == "cube2":
            already_in_c2 = any(
                t.get("path")
                and os.path.normcase(os.path.abspath(t["path"])) == norm_path
                and (t.get("cube") or owners.get(norm_path)) == "cube2"
                for t in getattr(self, "doc_tabs", [])
            )
            if not already_in_c2 and self._cube2_file_count() >= len(self.CUBE_FACE_ORDER):
                messagebox.showinfo(
                    "C2 Limit Reached",
                    "Cube 2 is limited to 6 files (one per 3D cube side). Clear a cube side to add another.",
                    parent=self.root,
                )
                return
        owners[norm_path] = assigned_cube

        text_exts = {
            ".txt", ".md", ".py", ".pyw", ".js", ".ts", ".jsx", ".tsx",
            ".json", ".yaml", ".yml", ".toml", ".ini", ".cfg", ".csv",
            ".html", ".css", ".c", ".cpp", ".h", ".hpp", ".cs", ".java",
            ".go", ".rs", ".sh", ".bat", ".ps1", ".sql", ".xml", ".log",
            ".lua", ".toc",
        }
        ext = os.path.splitext(norm_path)[1].lower()

        if ext in text_exts:
            for idx, tab in enumerate(getattr(self, "doc_tabs", [])):
                tab_path = tab.get("path")
                if not tab_path:
                    continue
                tab_norm = os.path.normcase(os.path.abspath(tab_path))
                if tab_norm == norm_path and (tab.get("cube") or "cube1") == assigned_cube:
                    self._tab_highlight_on = True
                    self._switch_to_tab(idx)
                    return

        self.current_file = abs_path
        norm_path = os.path.normcase(self.current_file)
        owners[norm_path] = assigned_cube
        slot = self._cube_slots.setdefault(assigned_cube, {})
        slot["spawned"] = True
        slot_tabs = list(slot.get("tabs", []))
        if self.current_file not in slot_tabs:
            slot_tabs.append(self.current_file)
        slot["tabs"] = slot_tabs
        slot["active"] = self.current_file
        if assigned_cube == "cube2":
            slot["awaiting_dependent_file"] = False
            self._tab_highlight_on = True
            self._sync_cube2_file_to_3d(self.current_file)
        if hasattr(self, "_sync_cube2_row"):
            self._sync_cube2_row()
        if hasattr(self, "_refresh_cube_indicator_styles"):
            self._refresh_cube_indicator_styles()
        self._sync_lock_state_for_current_file()
        self._write_backup_text(content, "onopen")
        self.marked_lines.clear()
        if self.file_locked:
            total_lines = len(content.split("\n"))
            saved_marks = self.locked_markers.get(self._lock_key(self.current_file), [])
            self.marked_lines.update(ln for ln in saved_marks if 1 <= ln <= total_lines)
        prev_protected = self.protected_range
        if 0 <= self.active_tab_idx < len(self.doc_tabs):
            self.doc_tabs[self.active_tab_idx]["protected_range"] = prev_protected
        self._clear_protected_highlight()
        self.hide_search()
        self.hide_goto()
        self.text.delete("1.0", tk.END)
        self.text.insert("1.0", content)
        self.opened_text = self.text.get("1.0", "end-1c")
        if 0 <= self.active_tab_idx < len(self.doc_tabs):
            self.doc_tabs[self.active_tab_idx]["opened_text"] = self.opened_text
        self.text.edit_reset()
        self._undo_checkpoints.clear()
        self._set_saved_snapshot()
        self._update_title()
        self.text.mark_set("insert", "1.0")
        self.text.see("1.0")
        if 0 <= self.active_tab_idx < len(self.doc_tabs):
            saved_prot = self.doc_tabs[self.active_tab_idx].get("protected_range")
            if saved_prot and self.doc_tabs[self.active_tab_idx].get("path") == self.current_file:
                self._apply_protected_range(*saved_prot)
        self._redraw_gutter()
        self._update_cursor_status()
        if True:
            matched_idx = next(
                (i for i, t in enumerate(self.doc_tabs)
                 if t.get("path") and os.path.normcase(os.path.abspath(t["path"])) == norm_path),
                -1,
            )
            if matched_idx >= 0:
                self.active_tab_idx = matched_idx
                self.doc_tabs[matched_idx]["cube"] = assigned_cube
                self.doc_tabs[matched_idx]["core"] = self._core_for_path(self.current_file, assigned_cube)
                self._snapshot_current_tab()
            elif 0 <= self.active_tab_idx < len(self.doc_tabs):
                all_tabs = getattr(self, "_all_doc_tabs", {})
                prev_tab = self.doc_tabs[self.active_tab_idx]
                prev_path = prev_tab.get("path")
                prev_is_readme = bool(prev_path and os.path.basename(prev_path).lower() == "readme.md")
                if prev_is_readme:
                    prev_key = os.path.normcase(os.path.abspath(prev_path))
                    readme_entry = dict(
                        prev_tab,
                        cube=prev_tab.get("cube") or "cube1",
                        marked_lines=set(prev_tab.get("marked_lines", ())),
                        saved_lines=list(prev_tab.get("saved_lines", [])),
                    )
                    all_tabs[prev_key] = readme_entry
                    if not any(
                        t.get("path") and os.path.normcase(os.path.abspath(t["path"])) == prev_key
                        for t in self.doc_tabs
                    ):
                        self.doc_tabs.insert(0, readme_entry)
                self.doc_tabs.append({
                    "path": self.current_file,
                    "cube": assigned_cube,
                    "core": self._core_for_path(self.current_file, assigned_cube),
                    "content": content,
                    "saved_lines": list(self.saved_lines),
                    "marked_lines": set(self.marked_lines),
                    "protected_range": self.protected_range,
                    "insert": self.text.index("insert"),
                })
                if len(self.doc_tabs) > 12:
                    overflow = len(self.doc_tabs) - 12
                    del self.doc_tabs[:overflow]
                self.active_tab_idx = len(self.doc_tabs) - 1
                cur_tab = self.doc_tabs[self.active_tab_idx]
                all_tabs[norm_path] = dict(
                    cur_tab,
                    cube=assigned_cube,
                    marked_lines=set(cur_tab.get("marked_lines", ())),
                    saved_lines=list(cur_tab.get("saved_lines", [])),
                )
                self._all_doc_tabs = all_tabs
            else:
                self._snapshot_current_tab()
            self.multi_file_mode = len(self.doc_tabs) >= 2
            if self.multi_file_mode:
                self._multifile_armed = False
            self._rebuild_tab_bar()
            self._sync_multifile_visibility()
            self.sync_cube_sides_from_tabs(max_sides=len(self.CUBE_FACE_ORDER))
        s = self.skin
        if hasattr(self, "_apply_core_theme_colors"):
            self._apply_core_theme_colors()
        else:
            self.text.tag_configure(
                "protected_hl",
                background=s["highlight_bg"],
                foreground=s["highlight_fg"],
                relief=tk.FLAT,
                borderwidth=0,
            )
            self.text.tag_configure(
                "protected_hl_blur",
                background=s["highlight_bg"],
                foreground=s["highlight_fg"],
                relief=tk.FLAT,
                borderwidth=0,
            )
            self.text.tag_configure("search_hit", background=s["search_hit_bg"], foreground=s["search_hit_fg"])
            core_key = self._active_core_key()
            lit_hex, dim_hex = self.CORE_COLORS.get(core_key, (s["search_active_bg"], s["search_active_fg"]))
            active_bg, active_fg = (s["search_active_bg"], s["search_active_fg"]) if core_key == "cube1" else (lit_hex, dim_hex)
            self.text.tag_configure("search_active", background=active_bg, foreground=active_fg)
        self.text.tag_configure("marked_line", background=s["marker_row_bg"])
        if (
            not getattr(self, "multi_file_mode", False)
            and self.bear_toggle_on
            and self.bear_img_mode == "bear_gif"
            and not self._bear_gif_frames
        ):
            self.set_bear_image_mode(self.bear_img_mode)

    def restore_opened_version(self):
        if self.file_locked:
            messagebox.showinfo("Locked", "Unlock the file before restoring it.", parent=self.root)
            return
        tab_opened = None
        if 0 <= getattr(self, "active_tab_idx", -1) < len(getattr(self, "doc_tabs", [])):
            tab_opened = self.doc_tabs[self.active_tab_idx].get("opened_text")
        baseline = tab_opened if tab_opened is not None else self.opened_text
        if baseline is None and self.current_file and os.path.isfile(self.current_file):
            with open(self.current_file, "r", encoding="utf-8", errors="replace") as f:
                baseline = f.read()
        if baseline is None:
            messagebox.showinfo("Restore", "Nothing to restore yet. Open a file first.", parent=self.root)
            return
        self.opened_text = baseline
        if self.text.get("1.0", "end-1c") == baseline:
            return
        prev_topmost = self.always_on_top
        if prev_topmost:
            self._apply_topmost(False, save=False)
        try:
            confirmed = messagebox.askyesno(
                "Restore opened version",
                "Replace everything with the version from when you opened this file?\n\nYour edits since then will be replaced (Ctrl+Z brings them back).",
                parent=self.root,
            )
        finally:
            if prev_topmost:
                self._apply_topmost(True, save=False)
        if not confirmed:
            return
        self._clear_protected_highlight()
        self.text.edit_separator()
        self.text.delete("1.0", tk.END)
        self.text.insert("1.0", baseline)
        self.text.edit_separator()
        self._undo_checkpoints.clear()
        self.marked_lines.clear()
        self.text.mark_set("insert", "1.0")
        self.text.see("1.0")
        self._on_content_changed()
        self._update_cursor_status()
        self._snapshot_current_tab()
        self.text.focus_force()

    def save_file(self, silent=False):
        if not self.current_file:
            path = filedialog.asksaveasfilename(title="Save File", defaultextension=".lua", filetypes=[("Lua Files", "*.lua"), ("Text Files", "*.txt"), ("All Files", "*.*")])
            if not path:
                return
            self.current_file = os.path.abspath(path)
        try:
            content = self.text.get("1.0", "end-1c")
            os.makedirs(os.path.dirname(self.current_file), exist_ok=True)
            with open(self.current_file, "w", encoding="utf-8", newline="") as f:
                f.write(content)
                f.flush()
                os.fsync(f.fileno())
            changed_ranges = self._get_manipulated_ranges()
            self._set_saved_snapshot()
            self._update_title()
            self._redraw_gutter()
            if not silent and changed_ranges:
                self._flash_save_hint(remaining=4, flash_ranges=changed_ranges)
        except Exception as exc:
            if not silent:
                messagebox.showerror("Save Error", f"Could not save file:\n{exc}")

    def _get_manipulated_ranges(self):
        total_lines = int(self.text.index("end-1c").split(".")[0])
        saved_len = len(self.saved_lines)
        ranges = []
        for line_no in range(1, total_lines + 1):
            cur_line = self.text.get(f"{line_no}.0", f"{line_no}.end")
            idx = line_no - 1
            if idx >= saved_len or cur_line != self.saved_lines[idx]:
                ranges.append((f"{line_no}.0", f"{line_no}.end"))
        return ranges

    def _flash_save_hint(self, remaining=8, flash_ranges=None):
        s = self.skin
        tag = "save_flash"

        if flash_ranges is None:
            flash_ranges = self._get_manipulated_ranges()
        if not flash_ranges or remaining <= 0:
            self.text.tag_remove(tag, "1.0", tk.END)
            return

        if remaining % 2 == 0:
            flash_bg = s.get("highlight_bg") or "#c04dff"
            flash_fg = s.get("highlight_fg") or "#12061c"
            try:
                self.text.tag_configure(tag, background=flash_bg, foreground=flash_fg)
            except tk.TclError:
                self.text.tag_configure(tag, background="#c04dff", foreground="#12061c")
            for start, end in flash_ranges:
                self.text.tag_add(tag, start, end)
            self.text.tag_raise(tag)
            if "protected_hl" in self.text.tag_names():
                self.text.tag_lower("protected_hl", tag)
        else:
            self.text.tag_remove(tag, "1.0", tk.END)

        self.root.after(70, lambda: self._flash_save_hint(remaining - 1, flash_ranges))

    def _on_exit_requested(self):
        
        if not self.current_file:
            self.save_file(silent=False)
            if not self.current_file:
                return
        elif self._has_unsaved_changes():
            self.save_file(silent=True)

        self._on_close()

    def _build_tray_image(self):
        if HAS_PIL:
            for p in (
                os.path.join(self.res_dir, "AmelieNotepad.png"),
                os.path.join(self.app_dir, "AmelieNotepad.png"),
                os.path.join(self.app_dir, "dist", "AmelieNotepad.png"),
            ):
                if os.path.isfile(p):
                    try:
                        return Image.open(p).convert("RGBA")
                    except Exception:
                        pass
            return Image.new("RGBA", (64, 64), (192, 77, 255, 255))
        return None

    def _start_tray_icon(self):
        if self._tray_icon is not None and self._tray_thread is not None and self._tray_thread.is_alive():
            return
        try:
            import pystray
        except Exception:
            return
        img = self._build_tray_image()
        if img is None:
            return

        def _show(_icon=None, _item=None):
            print("[TRAY] Open clicked", flush=True)
            try:
                self.root.after(0, self._bring_to_front)
            except Exception:
                forward_to_existing_instance("__FOCUS__")

        def _quit(_icon=None, _item=None):
            self.root.after(0, self._force_quit_from_tray)

        menu = pystray.Menu(
            pystray.MenuItem("Open AmelieNotepad", _show, default=True),
            pystray.MenuItem("Save & Quit", _quit),
        )
        self._tray_icon = pystray.Icon("AmelieNotepad", img, "AmelieNotepad", menu)
        self._tray_thread = threading.Thread(target=self._tray_icon.run, daemon=True)
        self._tray_thread.start()

    def _stop_tray_icon(self):
        icon = self._tray_icon
        self._tray_icon = None
        if icon is not None:
            try:
                icon.stop()
            except Exception:
                pass

    def _force_quit_from_tray(self):
        self._stop_tray_icon()
        self._on_close(allow_destroy=True)

    def _on_close(self, allow_destroy=False):
        try:
            self.root.update_idletasks()
            self._save_settings()
        except Exception:
            pass
        if self.current_file and self._has_unsaved_changes():
            self.save_file(silent=True)

        if not allow_destroy and (
            self._tray_icon is None
            or self._tray_thread is None
            or not self._tray_thread.is_alive()
        ):
            self._tray_icon = None
            self._tray_thread = None
            self._start_tray_icon()

        
        if not allow_destroy and self._tray_icon is not None:
            self.hide_search(restore_text_focus=False, clear_tags=False)
            self.hide_goto(restore_text_focus=False)
            self.root.withdraw()
            return

        self._stop_drag_scroll()
        if getattr(self, "_search_debounce_job", None) is not None:
            try:
                self.root.after_cancel(self._search_debounce_job)
            except Exception:
                pass
            self._search_debounce_job = None
        if self._topmost_guard_job is not None:
            try:
                self.root.after_cancel(self._topmost_guard_job)
            except Exception:
                pass
        self._stop_bear_gif()
        self._stop_tray_icon()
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

        threading.Thread(target=server_loop, daemon=True).start()

    def _bring_to_front(self):
        try:
            self.root.deiconify()
            self.root.state("normal")
            self.root.lift()
            if self.always_on_top:
                self.root.attributes("-topmost", True)
                self._set_win32_topmost(True)
            self._sync_bg_canvas()
            if self.bear_toggle_on:
                if self.bear_img_mode == "bear_gif" and self._bear_gif_frames:
                    self.floating_bear.configure(
                        image=self._bear_gif_frames[self._bear_gif_index],
                        text="",
                    )
                    self.floating_bear.place(relx=1.0, x=-34, y=10, anchor="ne")
                    self.floating_bear.lift()
                    if self._bear_gif_job is None and len(self._bear_gif_frames) > 1:
                        delay = self._bear_gif_delays[self._bear_gif_index] if self._bear_gif_delays else 90
                        self._bear_gif_job = self.root.after(delay, self._tick_bear_gif)
                elif self.bear_img_mode == "bear_gif":
                    self.set_bear_image_mode(self.bear_img_mode)
            self._redraw_gutter()
            self._force_win32_text_focus()
        except Exception as exc:
            print(f"[TRAY] restore error: {exc}", flush=True)

    def _handle_ipc_message(self, payload):
        self._bring_to_front()
        if payload != "__FOCUS__" and os.path.isfile(payload):
            self.load_file(payload)
        else:
            self.root.after(20, self._activate_from_taskbar)


    def _on_text_key_release(self, event=None):
        if event is not None:
            has_mod = bool(event.state & 0x4) or bool(event.state & 0x8) or bool(event.state & 0x20000)
            if not has_mod and (
                (event.char and event.char.isprintable())
                or event.keysym in ("space", "BackSpace", "Delete", "Return", "Tab")
            ):
                try:
                    self.text.edit_separator()
                except tk.TclError:
                    pass
        self._on_content_changed()
        self._update_cursor_status()
def main():
    try:
        import ctypes
        ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID("Amelie.AmelieNotepad.17")
    except Exception:
        pass
    fresh = "--fresh" in sys.argv[1:]
    args = [a for a in sys.argv[1:] if a != "--fresh"]
    target_file = os.path.abspath(args[0]) if len(args) > 0 and os.path.isfile(args[0]) else None
    if not fresh and forward_to_existing_instance(target_file):
        return
    root = tk.Tk()
    AmelieNotepad(root, initial_file=target_file)
    root.mainloop()


if __name__ == "__main__":
    main()
