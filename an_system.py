import os
import socket
import threading
import tkinter as tk
from an_skins import APP_PORT
from an_common import HAS_PIL, Image, forward_to_existing_instance


class SystemMixin:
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
                        with Image.open(p) as im:
                            img = im.convert("RGBA").copy()
                        img.thumbnail((64, 64))
                        return img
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
