import os
import re
import sys
import json
import glob
import socket
import threading
import datetime
import time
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
        "alpha": 0.64,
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
        try:
            self.opacity = max(0.25, min(1.0, float(self.settings.get("opacity", default_alpha))))
        except (TypeError, ValueError):
            self.opacity = default_alpha
        self.always_on_top = bool(self.settings.get("always_on_top", True))
        self.bear_toggle_on = bool(self.settings.get("bear_toggle_on", False))
        self.bear_img_mode = self.settings.get("bear_img_mode", "bear_gif")  # "bear_gif", "eye"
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

        skin = self.skin
        self.editor_font = skin["editor_font"]
        self.gutter_font = skin["gutter_font"]
        self.ui_font = skin["ui_font"]
        self.ui_font_bold = skin["ui_font_bold"]

        self.root.title("AmelieNotepad")
        self._geom_save_job = None
        saved_geom = self._sanitize_geometry(self.settings.get("window_geometry", "569x640"))
        self.root.geometry(saved_geom)
        self.root.minsize(370, 440)
        self.root.update_idletasks()
        self._enable_resizable_taskbar_window()

        self._apply_window_icons()
        self._build_ui()
        self._apply_skin(self.current_skin_key, save=False, use_skin_alpha=False)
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
        default_w, default_h = 569, 640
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

    def _build_ui(self):
        s = self.skin

        edge_cfg = {"bg": s["border"], "bd": 0, "highlightthickness": 0}
        self._edge_bars = {
            "n": tk.Frame(self.root, height=2, cursor="sb_v_double_arrow", **edge_cfg),
            "s": tk.Frame(self.root, height=2, cursor="sb_v_double_arrow", **edge_cfg),
            "w": tk.Frame(self.root, width=2, cursor="sb_h_double_arrow", **edge_cfg),
            "e": tk.Frame(self.root, width=2, cursor="sb_h_double_arrow", **edge_cfg),
        }
        self._edge_bars["n"].pack(side=tk.TOP, fill=tk.X)
        self._edge_bars["s"].pack(side=tk.BOTTOM, fill=tk.X)
        self._edge_bars["w"].pack(side=tk.LEFT, fill=tk.Y)
        self._edge_bars["e"].pack(side=tk.RIGHT, fill=tk.Y)

        for edge, bar in self._edge_bars.items():
            bar.bind("<ButtonPress-1>", lambda e, k=edge: self._begin_edge_resize(k, e))
            bar.bind("<B1-Motion>", self._drag_edge_resize)
            bar.bind("<ButtonRelease-1>", self._end_edge_resize)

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

        self.top_bar = tk.Frame(self.outer_frame, bg=s["bg_panel"], height=34)
        self.top_bar.pack(side=tk.TOP, fill=tk.X)
        self.top_bar.pack_propagate(False)

        self.top_border = tk.Frame(self.outer_frame, bg=s["border"], height=1)
        self.top_border.pack(side=tk.TOP, fill=tk.X)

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
        for label, cmd, pad in [
            ("Open", self.open_file_dialog, (6, 2)),
            ("Restore (Ctrl+R)", self.restore_opened_version, 2),
        ]:
            b = tk.Button(self.top_bar, text=label, command=cmd, **btn_style)
            b.pack(side=tk.LEFT, padx=pad)
            self.top_buttons.append(b)


        self.pin_btn = tk.Button(self.top_bar, text="Pin: ON", command=self.toggle_topmost, **btn_style)
        self.pin_btn.pack(side=tk.LEFT, padx=2)

        self.opacity_btn = tk.Button(
            self.top_bar,
            text=f"See-Through: {int(round(self.opacity * 100))}%",
            command=self.cycle_opacity,
            **btn_style,
        )
        self.opacity_btn.pack(side=tk.LEFT, padx=2)

        self.bear_toggle_btn = tk.Button(
            self.top_bar,
            text="Bear: ON" if self.bear_toggle_on else "Bear: OFF",
            command=self._toggle_bear_in_editor,
            **btn_style,
        )
        self.bear_toggle_btn.pack(side=tk.RIGHT, padx=6)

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

        self.resize_grip = tk.Label(self.status_bar, text="\u25e2", bg=s["bg_panel"], fg=s["accent"], font=s["ui_font_bold"], cursor="size_nw_se")
        self.resize_grip.pack(side=tk.RIGHT, padx=(0, 4))

        self.status_icon_lbl = None
        if self._status_icon:
            self.status_icon_lbl = tk.Label(self.status_bar, image=self._status_icon, bg=s["bg_panel"])
            self.status_icon_lbl.pack(side=tk.LEFT, padx=(8, 4))

        self.status_left = tk.Label(self.status_bar, text="AmelieNotepad", bg=s["bg_panel"], fg=s["accent"], font=s["ui_font_bold"])
        self.status_left.pack(side=tk.LEFT, padx=(2, 8))

        self.skin_btn = tk.Button(
            self.status_bar,
            text=f"Skin: {s['label']}",
            command=self._show_skin_menu,
            bg=s["bg_panel"],
            fg=s["text_fg"],
            activebackground=s["bg_input"],
            activeforeground=s["accent"],
            bd=0,
            padx=8,
            pady=1,
            font=s["ui_font"],
            cursor="hand2",
        )
        self.skin_btn.pack(side=tk.LEFT, padx=6)

        self.save_as_btn = tk.Button(
            self.status_bar,
            text="Save As",
            command=self.save_as_file,
            bg=s["bg_panel"],
            fg=s["text_fg"],
            activebackground=s["bg_input"],
            activeforeground=s["accent"],
            bd=0,
            padx=8,
            pady=1,
            font=s["ui_font"],
            cursor="hand2",
        )
        self.save_as_btn.pack(side=tk.LEFT, padx=2)

        self.status_right = tk.Label(self.status_bar, text="", bg=s["bg_panel"], fg=s["text_fg"], font=s["ui_font"])
        self.status_right.pack(side=tk.RIGHT, padx=10)

        self.editor_container = tk.Frame(self.outer_frame, bg=s["bg_main"])
        self.editor_container.pack(side=tk.TOP, fill=tk.BOTH, expand=True)

        self.gutter = tk.Canvas(self.editor_container, width=56, bg=s["gutter_bg"], highlightthickness=0, bd=0)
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
            undo=True, autoseparators=False, maxundo=-1, wrap=tk.NONE, bd=0, padx=10, pady=8,
            yscrollcommand=self._on_text_yscroll, xscrollcommand=self.h_scroll.set,
        )
        self._text_win_id = self.bg_canvas.create_window(0, 0, window=self.text, anchor="nw")
        self.bg_canvas.bind("<Configure>", self._sync_bg_canvas)

        if self._bear_btn_icon:
            self.floating_bear = tk.Label(self.editor_container, image=self._bear_btn_icon, bg=s["bg_panel"], bd=1, relief=tk.SOLID, cursor="hand2")
        else:
            self.floating_bear = tk.Label(self.editor_container, text="\U0001f9f8", bg=s["bg_panel"], fg=s["accent"], font=("Segoe UI Emoji", 14), bd=1, relief=tk.SOLID, cursor="hand2")
        for seq in ("<ButtonPress-1>", "<ButtonRelease-1>", "<B1-Motion>"):
            self.floating_bear.bind(seq, self._focus_editor_only)
        self.floating_bear.bind("<Double-Button-1>", lambda e: (self._open_search_bar_internal(), "break")[1])
        self.floating_bear.bind("<Triple-Button-1>", lambda e: (self.open_markdown_viewer(), "break")[1])
        self.floating_bear.bind("<Button-3>", lambda e: (self.cycle_bear_image(), "break")[1])

        if self.bear_toggle_on:
            self.floating_bear.place(relx=1.0, x=-34, y=10, anchor="ne")
            self.floating_bear.lift()

        self.v_scroll.command = self._on_scrollbar_y
        self.h_scroll.command = self.text.xview

        for widget in (self.title_bar, self.title_lbl):
            widget.bind("<ButtonPress-1>", self._start_window_drag)
            widget.bind("<B1-Motion>", self._on_window_drag)
            widget.bind("<ButtonRelease-1>", self._stop_window_drag)
        self.resize_grip.bind("<ButtonPress-1>", self._start_window_resize)
        self.resize_grip.bind("<B1-Motion>", self._on_window_resize)
        self.resize_grip.bind("<ButtonRelease-1>", self._stop_window_resize)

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

                none_color = ctypes.c_uint32(DWMWA_COLOR_NONE)
                dwmapi.DwmSetWindowAttribute(
                    hwnd, DWMWA_BORDER_COLOR, ctypes.byref(none_color), ctypes.sizeof(none_color)
                )
                dwmapi.DwmSetWindowAttribute(
                    hwnd, DWMWA_CAPTION_COLOR, ctypes.byref(none_color), ctypes.sizeof(none_color)
                )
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
            HTLEFT, HTRIGHT, HTTOP, HTTOPLEFT, HTTOPRIGHT = 10, 11, 12, 13, 14
            HTBOTTOM, HTBOTTOMLEFT, HTBOTTOMRIGHT = 15, 16, 17
            BORDER_MARGIN = 13

            class RECT(ctypes.Structure):
                _fields_ = [
                    ("left", ctypes.c_long),
                    ("top", ctypes.c_long),
                    ("right", ctypes.c_long),
                    ("bottom", ctypes.c_long),
                ]

            def _hit_test_border(h, lp):
                rect = RECT()
                if not user32.GetWindowRect(h, ctypes.byref(rect)):
                    return None
                val = int(ctypes.c_longlong(lp).value) if is_64 else int(ctypes.c_long(lp).value)
                x = ctypes.c_short(val & 0xFFFF).value
                y = ctypes.c_short((val >> 16) & 0xFFFF).value
                on_left = rect.left <= x < rect.left + BORDER_MARGIN
                on_right = rect.right - BORDER_MARGIN <= x < rect.right
                on_top = rect.top <= y < rect.top + BORDER_MARGIN
                on_bottom = rect.bottom - BORDER_MARGIN <= y < rect.bottom
                if on_top and on_left:
                    return HTTOPLEFT
                if on_top and on_right:
                    return HTTOPRIGHT
                if on_bottom and on_left:
                    return HTBOTTOMLEFT
                if on_bottom and on_right:
                    return HTBOTTOMRIGHT
                if on_left:
                    return HTLEFT
                if on_right:
                    return HTRIGHT
                if on_top:
                    return HTTOP
                if on_bottom:
                    return HTBOTTOM
                return None

            def _borderless_wndproc(h, msg, wparam, lparam):
                prev = self._prev_wndproc
                if not prev:
                    return 0
                if msg == WM_NCACTIVATE:

                    return CallWindowProc(prev, h, msg, 1, -1)
                if msg == WM_NCCALCSIZE and wparam:
                    return 0
                if msg == WM_NCHITTEST and self.root.state() != "iconic":
                    hit = _hit_test_border(h, lparam)
                    if hit is not None:
                        return hit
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

    def _flash_activation_target(self, duration_ms=260):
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
            self.root.geometry(f"{w}x{h}+{x}+{y}")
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

        self.title_bar.configure(bg=s["bg_panel"])
        self.title_lbl.configure(bg=s["bg_panel"], fg=s["accent"], font=self.ui_font_bold)
        for btn in (self.min_win_btn, self.close_win_btn):
            btn.configure(bg=s["bg_panel"], fg=s["title_fg"], activebackground=s["bg_input"], activeforeground=s["accent"], font=self.ui_font_bold)

        self.top_bar.configure(bg=s["bg_panel"])
        self.top_border.configure(bg=s["border"])
        self.bottom_border.configure(bg=s["border"])
        self.status_bar.configure(bg=s["bg_panel"])
        self.resize_grip.configure(bg=s["bg_panel"], fg=s["accent"], font=self.ui_font_bold)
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
        self._refresh_pin_button_style()
        self._refresh_lock_button_style()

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

        self.bg_canvas.configure(bg=s["bg_main"])
        self.text.configure(
            bg=s["bg_main"], fg=s["text_fg"], font=self.editor_font,
            spacing1=s["line_spacing"], spacing3=s["line_spacing"],
            insertbackground=s["accent"], selectbackground=s["highlight_bg"], selectforeground=s["highlight_fg"],
        )
        self._sync_bg_canvas()

        for scrollbar in (self.v_scroll, self.h_scroll):
            scrollbar.configure_palette(s["scroll_trough"], s["scroll_thumb"], s["scroll_active"], s["border"])

        self.text.tag_configure("protected_hl", background=s["highlight_bg"], foreground=s["highlight_fg"])
        self.text.tag_configure("protected_hl_blur", background=s["highlight_bg"], foreground=s["highlight_fg"])
        self.text.tag_configure("marked_line", background=s["marker_row_bg"])
        self.text.tag_configure("search_hit", background=s["search_hit_bg"], foreground=s["search_hit_fg"])
        self.text.tag_configure("search_active", background=s["search_active_bg"], foreground=s["search_active_fg"])

        target_alpha = s.get("alpha", 0.85) if use_skin_alpha else self.opacity
        self._apply_opacity(target_alpha, save=False)

        if self.search_bar.winfo_ismapped():
            self.update_search_matches()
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
        if self.always_on_top:
            self.pin_btn.configure(text="Pin: ON", bg=s["bg_input"], fg=s["accent"], activebackground=s["bg_input"], activeforeground=s["accent"])
        else:
            self.pin_btn.configure(text="Pin: OFF", bg=s["bg_panel"], fg=s["text_fg"], activebackground=s["bg_input"], activeforeground=s["accent"])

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
            print("LOCK CHECK:", k, "IN_SET:", k in self.locked_files, flush=True)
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
            print("LOCK SET:", key, "COUNT:", len(self.locked_files), flush=True)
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
        self.root.bind("<Control-z>", lambda e: (self._undo_checkpointed("Ctrl+Z"), "break")[1])
        self.root.bind("<Control-Z>", lambda e: (self._undo_checkpointed("Ctrl+Z"), "break")[1])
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
        self.root.bind("<Escape>", self._on_escape)
        self.root.bind("<Configure>", self._schedule_geometry_save)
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
        self.text.bind("<KeyPress>", self._on_text_key_press)
        self.text.bind("<KeyRelease>", self._on_text_key_release)
        self.text.bind("<Configure>", lambda e: self._redraw_gutter())
        self.text.bind("<MouseWheel>", lambda e: self.root.after_idle(self._redraw_gutter))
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
        self.text.mark_set("insert", cur_idx)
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
                self.text.tag_add("protected_hl", new_start, new_end)
                self.text.tag_raise("protected_hl")
            self._last_sel_range = (new_start, new_end)

    def _drag_scroll_tick(self):
        self.drag_scroll_job = None
        if not self.is_dragging or not self.drag_anchor:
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
        self._update_cursor_status()
        if event.x > w - 10 or event.x < 10 or event.y > h - 10 or event.y < 10:
            if self.drag_scroll_job is None:
                self.drag_scroll_job = self.root.after(16, self._drag_scroll_tick)
        else:
            self._stop_drag_scroll()
        return "break"

    def _on_text_mouse_up(self, _event):
        self._stop_drag_scroll()
        if not self.is_dragging:
            return "break"
        prev_start, prev_end = getattr(self, "_last_sel_range", (None, None))
        self.is_dragging = False
        self.drag_anchor = None
        self._last_drag_idx = None
        self._last_sel_range = (None, None)
        self._drag_cleared_protected = False

        if prev_start and prev_end and self.text.compare(prev_start, "!=", prev_end):
            self._apply_protected_range(prev_start, prev_end)
        else:
            try:
                sel_start, sel_end = self.text.index("sel.first"), self.text.index("sel.last")
                if sel_start != sel_end:
                    self._apply_protected_range(sel_start, sel_end)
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
            self._push_undo_checkpoint("copy")
            if not self._set_win32_clipboard(txt):
                self.root.clipboard_clear()
                self.root.clipboard_append(txt)
                self.root.update()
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

        is_line_replace = (
            not force_exact
            and self._should_preserve_paste_indent()
            and start_line == end_line
            and bool(line_indent)
            and start_col <= len(line_indent)
            and end_col >= line_end_col
            and "\n" not in clip_norm
            and not clip_norm.startswith((" ", "\t"))
        )
        if is_line_replace:
            clip = line_indent + clip_norm.lstrip(" \t")

        self._last_search_match = None
        self.text.delete(start, end)
        insert_start = self.text.index(start)
        self.text.insert(insert_start, clip)
        insert_end = self.text.index(f"{insert_start}+{len(clip)}c")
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
        before_text = self.text.get("1.0", "end-1c")
        if self._undo_checkpoints and before_text == self._undo_checkpoints[-1]["text"]:
            if hasattr(self, "top_hint"):
                self.top_hint.config(text="Undo stopped at checkpoint", fg=self.skin["muted_fg"])
                self.root.after(1400, lambda: self.top_hint.config(text="", fg=self.skin["muted_fg"]))
            return
        try:
            self.text.edit_separator()
            self.text.edit_undo()
        except tk.TclError:
            return
        after_text = self.text.get("1.0", "end-1c")
        if self._undo_checkpoints and after_text != before_text:
            cp = self._undo_checkpoints[-1]
            if after_text != cp["text"] and len(after_text) < len(cp["text"]):
                self.text.delete("1.0", tk.END)
                self.text.insert("1.0", cp["text"])
                self.text.mark_set("insert", cp["insert"])
                after_text = cp["text"]
        self._clear_protected_highlight()
        self._on_content_changed()
        self._update_cursor_status()

    def _selection_counts_text(self):
        rng = self._get_active_protected_range()
        if rng:
            selected = self.text.get(*rng)
        elif self.text.tag_ranges("sel"):
            selected = self.text.get(tk.SEL_FIRST, tk.SEL_LAST)
        else:
            return ""
        if not selected:
            return ""
        return f"Selected: {len(selected)}"

    def _update_cursor_status(self):
        try:
            label = self._selection_counts_text()
            if label == getattr(self, "_last_status_right_label", None):
                return
            self._last_status_right_label = label
            s = self.skin
            fg = s["accent"] if label else s["text_fg"]
            self.status_right.config(text=label, fg=fg)
        except Exception:
            pass

    def _on_text_yscroll(self, first, last):
        self.v_scroll.set(first, last)
        self._schedule_gutter_redraw()

    def _on_scrollbar_y(self, *args):
        self.text.yview(*args)
        self._schedule_gutter_redraw()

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


    def _stop_bear_gif(self):
        if self._bear_gif_job is not None:
            try:
                self.root.after_cancel(self._bear_gif_job)
            except Exception:
                pass
            self._bear_gif_job = None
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
        if not self._bear_gif_frames or not self.bear_toggle_on:
            return
        self._bear_gif_index = (self._bear_gif_index + 1) % len(self._bear_gif_frames)
        try:
            self.floating_bear.configure(image=self._bear_gif_frames[self._bear_gif_index], text="")
        except Exception:
            return
        delay = self._bear_gif_delays[self._bear_gif_index] if self._bear_gif_delays else 90
        self._bear_gif_job = self.root.after(delay, self._tick_bear_gif)

    def _load_bear_image(self):
        self._stop_bear_gif()
        mode = self.bear_img_mode
        if mode == "eye":
            filenames = ["AmelieNotepad.png"]
            target_size = 140
        else:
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
      order = ("bear_gif", "eye")
      try:
          idx = (order.index(self.bear_img_mode) + 1) % len(order)
      except ValueError:
          idx = 0
      self.set_bear_image_mode(order[idx])

    def _show_bear_menu(self):
        menu = tk.Menu(self.root, tearoff=0)
        menu.add_command(label="Bear GIF (Bear.gif)", command=lambda: self.set_bear_image_mode("bear_gif"))
        menu.add_command(label="Eye (Eye.png)", command=lambda: self.set_bear_image_mode("eye"))
        menu.add_separator()
        menu.add_command(label="Cycle Next", command=self.cycle_bear_image)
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
            self.set_bear_image_mode(self.bear_img_mode)
        else:
            self.bear_toggle_btn.configure(text="Bear: OFF")
            self._stop_bear_gif()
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

    def open_markdown_viewer(self):
        s = self.skin
        raw = self.text.get("1.0", "end-1c")
        title_name = os.path.basename(self.current_file) if self.current_file else "Untitled"

        existing = getattr(self, "_md_viewer_win", None)
        if existing is not None:
            try:
                if existing.winfo_exists():
                    existing.lift()
                    existing.focus_force()
                    return
            except Exception:
                pass

        win = tk.Toplevel(self.root)
        self._md_viewer_win = win
        def _on_md_close():
            if getattr(self, "_md_viewer_win", None) is win:
                self._md_viewer_win = None
            try:
                win.destroy()
            except Exception:
                pass
        win.protocol("WM_DELETE_WINDOW", _on_md_close)
        win.title(f"Markdown Preview \u2014 {title_name}")
        win.geometry("680x560")
        win.overrideredirect(True)
        win.configure(bg=s["bg_main"])
        if self.always_on_top:
            win.attributes("-topmost", True)
        try:
            win.attributes("-alpha", self.opacity)
        except Exception:
            pass

        top = tk.Frame(win, bg=s["bg_panel"], height=32)
        top.pack(side=tk.TOP, fill=tk.X)
        md_lbl = tk.Label(
            top,
            text=f"MD VIEWER // {title_name}",
            bg=s["bg_panel"],
            fg=s["accent"],
            font=self.ui_font_bold,
            cursor="fleur",
        )
        md_lbl.pack(side=tk.LEFT, padx=10, pady=6)

        md_drag = {"x": 0, "y": 0}
        def _md_drag_start(e):
            md_drag["x"] = e.x_root - win.winfo_x()
            md_drag["y"] = e.y_root - win.winfo_y()
        def _md_drag_move(e):
            win.geometry(f"+{e.x_root - md_drag['x']}+{e.y_root - md_drag['y']}")
        for w in (top, md_lbl):
            w.bind("<ButtonPress-1>", _md_drag_start)
            w.bind("<B1-Motion>", _md_drag_move)

        tk.Button(
            top,
            text="\u2715",
            command=_on_md_close,
            bg=s["bg_panel"],
            fg=s["title_fg"],
            activebackground=s["bg_input"],
            activeforeground=s["accent"],
            bd=0,
            padx=10,
            font=self.ui_font_bold,
            cursor="hand2",
        ).pack(side=tk.RIGHT)

        viewer = tk.Text(
            win,
            bg=s["bg_main"],
            fg=s["text_fg"],
            font=self.editor_font,
            wrap=tk.WORD,
            bd=0,
            padx=16,
            pady=12,
            spacing1=4,
            spacing3=4,
            cursor="arrow",
        )
        viewer.pack(fill=tk.BOTH, expand=True)

        base_family = self.editor_font[0]
        base_size = self.editor_font[1] if len(self.editor_font) > 1 else 12
        viewer.tag_configure("h1", font=(base_family, base_size + 8, "bold"), foreground=s["accent"], spacing1=10, spacing3=6)
        viewer.tag_configure("h2", font=(base_family, base_size + 5, "bold"), foreground=s["title_fg"], spacing1=8, spacing3=4)
        viewer.tag_configure("h3", font=(base_family, base_size + 2, "bold"), foreground=s["accent"], spacing1=6, spacing3=3)
        viewer.tag_configure("bold", font=(base_family, base_size, "bold"), foreground=s["title_fg"])
        viewer.tag_configure("italic", font=(base_family, base_size, "italic"))
        viewer.tag_configure("code_inline", background=s["bg_input"], foreground=s["status_ok_fg"])
        viewer.tag_configure("code_block", background=s["bg_panel"], foreground=s["status_ok_fg"], lmargin1=16, lmargin2=16)
        viewer.tag_configure("quote", background=s["bg_panel"], foreground=s["muted_fg"], lmargin1=14, lmargin2=14)
        viewer.tag_configure("bullet", lmargin1=18, lmargin2=32)

        def _insert_inline(line_str, extra_tags=()):
            token_re = re.compile(r"(`[^`]+`|\*\*[^*]+\*\*|\*[^*\n]+\*)")
            pos = 0
            for m in token_re.finditer(line_str):
                if m.start() > pos:
                    viewer.insert(tk.END, line_str[pos:m.start()], extra_tags)
                tok = m.group(0)
                if tok.startswith("`"):
                    viewer.insert(tk.END, tok[1:-1], extra_tags + ("code_inline",))
                elif tok.startswith("**"):
                    viewer.insert(tk.END, tok[2:-2], extra_tags + ("bold",))
                else:
                    viewer.insert(tk.END, tok[1:-1], extra_tags + ("italic",))
                pos = m.end()
            if pos < len(line_str):
                viewer.insert(tk.END, line_str[pos:], extra_tags)
            viewer.insert(tk.END, "\n", extra_tags)

        in_code = False
        for line in raw.splitlines():
            stripped = line.lstrip()
            if stripped.startswith("```"):
                in_code = not in_code
                continue
            if in_code:
                viewer.insert(tk.END, line + "\n", ("code_block",))
            elif line.startswith("### "):
                viewer.insert(tk.END, line[4:] + "\n", ("h3",))
            elif line.startswith("## "):
                viewer.insert(tk.END, line[3:] + "\n", ("h2",))
            elif line.startswith("# "):
                viewer.insert(tk.END, line[2:] + "\n", ("h1",))
            elif stripped.startswith("> "):
                _insert_inline(stripped[2:], ("quote",))
            elif re.match(r"^[-*+]\s+", stripped):
                bullet_text = re.sub(r"^[-*+]\s+", "\u2022 ", stripped)
                _insert_inline(bullet_text, ("bullet",))
            else:
                _insert_inline(line)

        viewer.configure(state=tk.DISABLED)
        win.bind("<Escape>", lambda _e: _on_md_close())

    def _focus_editor_only(self, _event=None):
        self._focus_lost_at = 0.0
        self._refocus_pending = False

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
                self.gutter.create_oval(7, y + h // 2 - 3, 13, y + h // 2 + 3, fill=s["accent"], outline="")
            self.gutter.create_text(48, y + h // 2, text=str(line_num), anchor="e", fill=s["accent"] if is_marked else s["muted_fg"], font=self.gutter_font)
        self._refresh_marker_tags()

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
        if is_multi:
            self.text.tag_configure("search_hit", background="#ff2a85", foreground="#ffffff")
            self.text.tag_configure("search_active", background="#00f5d4", foreground="#050811")
        else:
            self.text.tag_configure("search_hit", background=s["highlight_bg"], foreground=s["highlight_fg"])
            self.text.tag_configure("search_active", background=s["highlight_bg"], foreground=s["highlight_fg"])
        self.text.tag_lower("search_hit")
        self.text.tag_lower("search_active")
        self.text.tag_lower("marked_line")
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
            if len(self.search_matches) == 1:
                self.text.tag_remove("search_hit", "1.0", tk.END)
                self._apply_protected_range(pos, end_pos)
            else:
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

    def _update_title(self):
        name = os.path.basename(self.current_file) if self.current_file else "Untitled"
        dirty = "*" if self._has_unsaved_changes() else ""
        self.root.title(f"{dirty}{name} - AmelieNotepad")
        self.title_lbl.config(text=f"AMELIE // {dirty}{name.upper()}")
        self.status_left.config(text=f"AmelieNotepad  \u2022  {dirty}{name}")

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
        try:
            base = os.path.basename(self.current_file)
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
        if self.current_file and self._has_unsaved_changes():
            self.save_file(silent=True)
        try:
            with open(filepath, "r", encoding="utf-8", errors="replace") as f:
                content = f.read()
        except Exception as exc:
            messagebox.showerror("Open Error", f"Could not open file:\n{exc}")
            return
        self.current_file = os.path.abspath(filepath)
        self._sync_lock_state_for_current_file()
        self._write_backup_text(content, "onopen")
        self.marked_lines.clear()
        if self.file_locked:
            total_lines = len(content.split("\n"))
            saved_marks = self.locked_markers.get(self._lock_key(self.current_file), [])
            self.marked_lines.update(ln for ln in saved_marks if 1 <= ln <= total_lines)
        self._clear_protected_highlight()
        self.hide_search()
        self.hide_goto()
        self.text.delete("1.0", tk.END)
        self.text.insert("1.0", content)
        self.opened_text = self.text.get("1.0", "end-1c")
        self.text.edit_reset()
        self._undo_checkpoints.clear()
        self._set_saved_snapshot()
        self._update_title()
        self.text.mark_set("insert", "1.0")
        self.text.see("1.0")
        self._redraw_gutter()
        self._update_cursor_status()
        s = self.skin
        self.text.tag_configure("protected_hl", background=s["highlight_bg"], foreground=s["highlight_fg"])
        self.text.tag_configure("protected_hl_blur", background=s["highlight_bg"], foreground=s["highlight_fg"])
        self.text.tag_configure("marked_line", background=s["marker_row_bg"])
        self.text.tag_configure("search_hit", background=s["search_hit_bg"], foreground=s["search_hit_fg"])
        self.text.tag_configure("search_active", background=s["search_active_bg"], foreground=s["search_active_fg"])
        if self.bear_toggle_on and self.bear_img_mode == "bear_gif" and not self._bear_gif_frames:
            self.set_bear_image_mode(self.bear_img_mode)

    def restore_opened_version(self):
        if self.file_locked:
            messagebox.showinfo("Locked", "Unlock the file before restoring it.", parent=self.root)
            return
        if self.opened_text is None:
            messagebox.showinfo("Restore", "Nothing to restore yet. Open a file first.", parent=self.root)
            return
        if self.text.get("1.0", "end-1c") == self.opened_text:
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
        self.text.insert("1.0", self.opened_text)
        self.text.edit_separator()
        self._undo_checkpoints.clear()
        self.marked_lines.clear()
        self.text.mark_set("insert", "1.0")
        self.text.see("1.0")
        self._on_content_changed()
        self._update_cursor_status()
        self.text.focus_force()

    def save_file(self, silent=False):
        if self.file_locked and silent:
            return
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
            if not silent:
                if changed_ranges:
                    self.text.see(changed_ranges[0][0])
                self._flash_save_hint(remaining=8, flash_ranges=changed_ranges or None)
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

        if not flash_ranges:
            flash_ranges = self._get_manipulated_ranges()
            if not flash_ranges:
                cur_line = int(self.text.index("insert").split(".")[0])
                flash_ranges = [(f"{cur_line}.0", f"{cur_line}.end")]

        if remaining <= 0:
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

        self.root.after(160, lambda: self._flash_save_hint(remaining - 1, flash_ranges))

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
    target_file = os.path.abspath(sys.argv[1]) if len(sys.argv) > 1 and os.path.isfile(sys.argv[1]) else None
    if forward_to_existing_instance(target_file):
        return
    root = tk.Tk()
    AmelieNotepad(root, initial_file=target_file)
    root.mainloop()


if __name__ == "__main__":
    main()
