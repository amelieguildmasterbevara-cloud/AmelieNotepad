import os
import json
from an_skins import SKINS


class SettingsMixin:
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
                "gutter_compact_over_9k": bool(
                    getattr(self, "gutter_compact_over_9k", False)
                ),
                "scrollbars_88_enabled": bool(
                    getattr(self, "scrollbars_88_enabled", False)
                ),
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
