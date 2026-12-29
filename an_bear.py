import os
import time
import tkinter as tk
from an_common import HAS_PIL, Image, ImageTk


class BearMixin:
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
