import os
import tkinter as tk
from tkinter import messagebox
from an_skins import SKINS


class TabsMixin:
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
            "yview": self.text.yview()[0],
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

        if getattr(self, "_startup_complete", False):
            try:
                self.tab_bar.update_idletasks()
                if has_primary:
                    primary_bar.update_idletasks()
            except Exception:
                pass

        bar_w = self.tab_bar.winfo_width()
        if bar_w <= 1:
            bar_w = max(370, self.root.winfo_width() - 8)
        avail_w = max(80, bar_w - 12)

        def _make_tab_btn(parent, i, tab, is_current_override=False):
            tab_path = tab.get("path")
            tab_norm = os.path.normcase(os.path.abspath(tab_path)) if tab_path else ""
            raw_label = os.path.basename(tab_path) if tab_path else "Untitled"
            label = self._shorten_filename(raw_label, max_len=13)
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
            def _hex_dist(a, b):
                a = (a or "").lstrip("#")
                b = (b or "").lstrip("#")
                if len(a) != 6 or len(b) != 6:
                    return 999
                return (
                    abs(int(a[0:2], 16) - int(b[0:2], 16))
                    + abs(int(a[2:4], 16) - int(b[2:4], 16))
                    + abs(int(a[4:6], 16) - int(b[4:6], 16))
                )

            palette = self._get_theme_tab_palette()
            skin_accent = s.get("accent") or palette.get("active_border") or s.get("gutter_divider")
            if _hex_dist(skin_accent, palette["active_bg"]) < 140:
                active_outline = self._blend_hex(palette["active_fg"], palette["active_bg"], 0.65)
            else:
                active_outline = self._blend_hex(skin_accent, palette["active_bg"], 0.85)

            if is_active_core_tab:
                btn_bg = palette["active_bg"]
                btn_fg = palette["active_fg"]
                border_col = active_outline if is_current else palette["active_border"]
                relief_mode = tk.SOLID
                bd_px = 2
                hi_px = 2 if is_current else 1
            else:
                btn_bg = palette["dim_bg"]
                btn_fg = palette["dim_fg"]
                border_col = s["gutter_divider"]
                relief_mode = tk.FLAT
                bd_px = 1
                hi_px = 0

            show_ring = bool(is_current or is_flashing)
            ring_bg = active_outline if show_ring else parent.cget("bg")

            btn_holder = tk.Frame(
                parent,
                bg=ring_bg,
                padx=2 if show_ring else 0,
                pady=2 if show_ring else 0,
            )

            btn = tk.Button(
                btn_holder,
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
                highlightcolor=border_col,
                padx=5,
                pady=1,
                font=self.ui_font_bold if is_current else self.ui_font,
                cursor="hand2",
            )
            btn.pack(fill=tk.BOTH, expand=True)
            if len(self.doc_tabs) > 1:
                btn.bind("<Button-3>", lambda e, idx=i: (self._close_tab_at(idx), "break")[1])
            else:
                btn.bind("<Button-3>", lambda e: "break")
            return btn_holder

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
            startup_done = bool(getattr(self, "_startup_complete", False))
            for i, tab, is_cur in remaining_tabs:
                btn = _make_tab_btn(primary_bar, i, tab, is_cur)
                if startup_done:
                    try:
                        btn.update_idletasks()
                    except Exception:
                        pass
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
            if startup_done:
                try:
                    btn.update_idletasks()
                except Exception:
                    pass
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
            if hasattr(self, "_write_backup_text"):
                self._write_backup_text(self.text.get("1.0", "end-1c"), tag="onswitch")
            self.save_file(silent=True)
        self._snapshot_current_tab()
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
        if "yview" in tab and tab["yview"] is not None:
            self.text.yview_moveto(tab["yview"])
        else:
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
        total_lines = int(self.text.index("end-1c").split(".")[0])
        self._sync_gutter_width(total_lines, allow_shrink=True, force=True)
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
            total_lines = int(self.text.index("end-1c").split(".")[0])
            self._sync_gutter_width(total_lines, allow_shrink=True, force=True)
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
            total_lines = int(self.text.index("end-1c").split(".")[0])
            self._sync_gutter_width(total_lines, allow_shrink=True, force=True)
            self._redraw_gutter()
            self._update_cursor_status()
        if len(self.doc_tabs) == 1:
            self.active_tab_idx = 0
            only_tab = self.doc_tabs[0]
            self.current_file = only_tab["path"]
            self._sync_lock_state_for_current_file()
            self._sync_multifile_visibility()
            self._update_title()
            total_lines = int(self.text.index("end-1c").split(".")[0])
            self._sync_gutter_width(total_lines, allow_shrink=True, force=True)
            self._redraw_gutter()
            self._update_cursor_status()
        else:
            self._sync_multifile_visibility()

    def _on_text_right_click_multifile(self, event):
        return "break"
