import os
import subprocess
import sys
import tkinter as tk
try:
    import PIL.JpegImagePlugin  # noqa: F401
except Exception:
    pass
from an_skins import DEFAULT_SKIN, SKINS
from an_common import forward_to_existing_instance, get_app_dir, get_resource_dir
from an_settings import SettingsMixin
from an_window import WindowMixin
from an_cube import CubeMixin
from an_cube3d import Cube3DMixin
from an_tabs import TabsMixin
from an_ui import UiMixin
from an_theme import ThemeMixin
from an_lock import LockMixin
from an_events import EventsMixin
from an_protected import ProtectedMixin
from an_search import SearchMixin
from an_clipboard import ClipboardMixin
from an_editing import EditingMixin
from an_markers import MarkersMixin
from an_bear import BearMixin
from an_files import FilesMixin
from an_system import SystemMixin


class AmelieNotepad(
    SettingsMixin,
    WindowMixin,
    CubeMixin,
    Cube3DMixin,
    TabsMixin,
    UiMixin,
    ThemeMixin,
    LockMixin,
    EventsMixin,
    ProtectedMixin,
    SearchMixin,
    ClipboardMixin,
    EditingMixin,
    MarkersMixin,
    BearMixin,
    FilesMixin,
    SystemMixin,
):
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

        self.text.tag_configure("protected_hl", background=s["highlight_bg"], foreground=s["highlight_fg"])
        self.text.tag_configure("protected_hl_blur", background=s["highlight_bg"], foreground=s["highlight_fg"])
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
        self.init_fresh_readme_cube_faces(clear_saved=True)
        if self.current_file:
            self._cube_slots["cube1"]["tabs"] = [self.current_file]
            self._cube_slots["cube1"]["active"] = self.current_file
            if not self._cube_face_files.get("FRONT"):
                self._cube_face_files["FRONT"] = os.path.abspath(self.current_file)

        self._apply_core_theme_colors()
        self._refresh_scroll_88_style()
        self._sync_multifile_visibility()
        self._circuit_pulse_on = True
        self._startup_complete = True
        self.root.after(150, self._start_ipc_server)
        self.root.after(250, self._start_tray_icon)

    CUBE_FACE_ORDER = ("FRONT", "RIGHT", "BACK", "LEFT", "TOP", "BOTTOM")

    CUBE_FACE_COLORS = {
        "FRONT": "#38e8ff",
        "RIGHT": "#e879f9",
        "BACK": "#2b1b4d",
        "LEFT": "#c04dff",
        "TOP": "#61ffca",
        "BOTTOM": "#52586b",
    }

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
    import faulthandler
    fault_file = None
    try:
        fault_file = open(os.path.join(get_app_dir(), "fault.log"), "a", buffering=1, encoding="utf-8")
        faulthandler.enable(file=fault_file, all_threads=True)
    except Exception:
        pass
    root = tk.Tk()
    def _on_tk_callback_error(exc, val, tb):
        try:
            import traceback
            log_p = os.path.join(get_app_dir(), "tk_callback_err.log")
            with open(log_p, "a", encoding="utf-8") as f:
                f.write("".join(traceback.format_exception(exc, val, tb)) + "\n")
        except Exception:
            pass
    root.report_callback_exception = _on_tk_callback_error
    AmelieNotepad(root, initial_file=target_file)
    try:
        root.mainloop()
    finally:
        if fault_file is not None:
            try:
                fault_file.close()
            except Exception:
                pass


if __name__ == "__main__":
    main()
