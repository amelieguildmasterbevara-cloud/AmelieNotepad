import os
import glob
import datetime
import tkinter as tk
from tkinter import filedialog
from tkinter import messagebox
from an_common import SCRATCH_NOTES, ensure_scratch_note, get_scratch_note_path


class FilesMixin:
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
        scratch_names = {entry["filename"].lower() for entry in SCRATCH_NOTES.values()}
        if base.lower() in scratch_names:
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
        previous_file = self.current_file
        initial_name = os.path.basename(previous_file) if previous_file else ""
        initial_dir = os.path.dirname(previous_file) if previous_file else self.app_dir
        path = filedialog.asksaveasfilename(
            title="Save As",
            initialdir=initial_dir,
            initialfile=initial_name,
            filetypes=[("All Files", "*.*"), ("Lua Files", "*.lua"), ("Text Files", "*.txt")],
        )
        if not path:
            return
        new_abs = os.path.abspath(path)
        self.current_file = new_abs
        self.save_file(silent=False)

        if previous_file:
            prev_norm = os.path.normcase(os.path.abspath(previous_file))
            for core_id in ("cube1", "cube2"):
                scratch_norm = os.path.normcase(get_scratch_note_path(core_id, base_dir=self.app_dir))
                if prev_norm == scratch_norm and prev_norm != os.path.normcase(new_abs):
                    ensure_scratch_note(core_id=core_id, base_dir=self.app_dir)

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
                if not getattr(self, "_limit_notice_pending", False):
                    self._limit_notice_pending = True

                    def _show_c2_limit():
                        self._limit_notice_pending = False
                        try:
                            messagebox.showinfo(
                                "C2 Limit Reached",
                                "Cube 2 is limited to 6 files (one per 3D cube side). Clear a cube side to add another.",
                                parent=self.root,
                            )
                        except Exception:
                            pass

                    self.root.after_idle(_show_c2_limit)
                return
        elif assigned_cube == "cube1":
            already_in_c1 = any(
                t.get("path")
                and os.path.normcase(os.path.abspath(t["path"])) == norm_path
                and (t.get("cube") or owners.get(norm_path) or "cube1") == "cube1"
                for t in getattr(self, "doc_tabs", [])
            )
            if not already_in_c1 and self._cube1_file_count() >= 4:
                if not getattr(self, "_limit_notice_pending", False):
                    self._limit_notice_pending = True

                    def _show_c1_limit():
                        self._limit_notice_pending = False
                        try:
                            messagebox.showinfo(
                                "C1 Limit Reached",
                                "Cube 1 is limited to 4 files. Close a C1 tab or switch to C2 to open another.",
                                parent=self.root,
                            )
                        except Exception:
                            pass

                    self.root.after_idle(_show_c1_limit)
                return
        self._lenient_takeover_owner(norm_path, abs_path, assigned_cube, incoming_content=content)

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
        total_lines = int(self.text.index("end-1c").split(".")[0])
        if getattr(self, "_startup_complete", False):
            self._sync_gutter_width(total_lines, allow_shrink=True, force=True)
        else:
            self.root.after_idle(
                lambda n=total_lines: self._sync_gutter_width(n, allow_shrink=True, force=True)
            )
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
            self.text.tag_configure("search_hit", background="#e858c8", foreground="#16071d")
            self.text.tag_configure("search_active", background="#78c85a", foreground="#0c170b")
            self.text.tag_raise("search_hit")
            self.text.tag_raise("search_active")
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
        try:
            if hasattr(self, "_clear_protected_highlight"):
                self._clear_protected_highlight()
            self.text.edit_separator()
            self.text.delete("1.0", tk.END)
            self.text.insert("1.0", baseline)
            self.text.edit_separator()
            if hasattr(self, "_undo_checkpoints"):
                self._undo_checkpoints.clear()
            if hasattr(self, "marked_lines"):
                self.marked_lines.clear()
            self.text.mark_set("insert", "1.0")
            self.text.see("1.0")
            if hasattr(self, "_on_content_changed"):
                self._on_content_changed()
            if hasattr(self, "_update_cursor_status"):
                self._update_cursor_status()
            if hasattr(self, "_snapshot_current_tab"):
                self._snapshot_current_tab()
            self.text.focus_force()
        except Exception as exc:
            messagebox.showerror("Restore Error", f"Could not restore opened version:\n{exc}", parent=self.root)

    def _backup_before_takeover(self, filepath, content=None, tag="takeover"):
        if not filepath:
            return
        base = os.path.basename(filepath)
        scratch_names = {entry["filename"].lower() for entry in SCRATCH_NOTES.values()}
        if base.lower() in scratch_names:
            return
        try:
            if content is None and os.path.isfile(filepath):
                with open(filepath, "r", encoding="utf-8", errors="replace") as f:
                    content = f.read()
            if content is not None:
                self._write_backup_text(content, tag=tag)
        except Exception:
            pass

    def _lenient_takeover_owner(self, norm_path, filepath, new_cube, incoming_content=None):
        owners = getattr(self, "_cube_owners", None)
        if owners is None:
            owners = {}
            self._cube_owners = owners

        prev_owner = owners.get(norm_path)
        if prev_owner and prev_owner != new_cube:
            # Snapshot disk/buffer before handing ownership over
            existing_tab_content = None
            for tab in getattr(self, "doc_tabs", []):
                t_path = tab.get("path")
                if t_path and os.path.normcase(os.path.abspath(t_path)) == norm_path:
                    if (tab.get("cube") or "cube1") == prev_owner:
                        if tab.get("content", "").split("\n") != tab.get("saved_lines", []):
                            existing_tab_content = tab.get("content")
                        tab["cube"] = new_cube
                        tab["core"] = self._core_for_path(filepath, new_cube)

            self._backup_before_takeover(
                filepath,
                content=existing_tab_content if existing_tab_content is not None else incoming_content,
                tag=f"takeover_{prev_owner}_to_{new_cube}",
            )

            # Detach from old core slot so both cores don't claim active ownership
            old_slot = getattr(self, "_cube_slots", {}).get(prev_owner)
            if isinstance(old_slot, dict):
                old_tabs = [p for p in old_slot.get("tabs", []) if os.path.normcase(os.path.abspath(p)) != norm_path]
                old_slot["tabs"] = old_tabs
                if old_slot.get("active") and os.path.normcase(os.path.abspath(old_slot["active"])) == norm_path:
                    old_slot["active"] = old_tabs[-1] if old_tabs else None

            self._takeover_pending_backup = norm_path

        owners[norm_path] = new_cube
        return prev_owner

    def save_file(self, silent=False, save_all_tabs=True):
        if not self.current_file:
            path = filedialog.asksaveasfilename(title="Save File", defaultextension=".lua", filetypes=[("Lua Files", "*.lua"), ("Text Files", "*.txt"), ("All Files", "*.*")])
            if not path:
                return
            self.current_file = os.path.abspath(path)
        try:
            content = self.text.get("1.0", "end-1c")
            norm_cur = os.path.normcase(os.path.abspath(self.current_file))
            if getattr(self, "_takeover_pending_backup", None) == norm_cur:
                self._backup_before_takeover(self.current_file, content=content, tag="pre_takeover_save")
                self._takeover_pending_backup = None
            os.makedirs(os.path.dirname(self.current_file), exist_ok=True)
            with open(self.current_file, "w", encoding="utf-8", newline="") as f:
                f.write(content)
                f.flush()
                os.fsync(f.fileno())
            changed_ranges = self._get_manipulated_ranges()
            self._set_saved_snapshot()
            if hasattr(self, "_snapshot_current_tab"):
                self._snapshot_current_tab()
            if save_all_tabs and hasattr(self, "_save_tab_at"):
                tabs = list(getattr(self, "doc_tabs", []))
                active_idx = getattr(self, "active_tab_idx", -1)
                for idx, tab in enumerate(tabs):
                    if idx == active_idx or not tab.get("path"):
                        continue
                    if tab.get("content", "").split("\n") != tab.get("saved_lines", []):
                        self._save_tab_at(idx)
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
