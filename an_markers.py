class MarkersMixin:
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

    def _cube_status(self, msg):
        return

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

    def _mark_end_from_protected_or_line(self):
        if self._markers_locked():
            return
        rng = self._get_active_protected_range() if hasattr(self, "_get_active_protected_range") else None
        if rng:
            start_idx, _old_end = rng
            line_no = self.text.index(start_idx).split(".")[0]
            end_idx = self.text.index(f"{line_no}.end")
        else:
            ins = self.text.index("insert")
            line_no = ins.split(".")[0]
            start_idx = f"{line_no}.0"
            end_idx = self.text.index(f"{line_no}.end")

        self.text.mark_set("end_delete_mark", end_idx)
        self.text.mark_gravity("end_delete_mark", "right")
        self._end_delete_anchor = start_idx

        if hasattr(self, "_apply_protected_range"):
            self._apply_protected_range(start_idx, end_idx)
        else:
            self.text.tag_remove("protected_hl", "1.0", "end")
            self.text.tag_add("protected_hl", start_idx, end_idx)
            self.text.tag_raise("protected_hl")
            self.protected_range = (start_idx, end_idx)

        self.text.mark_set("insert", end_idx)
        self.text.see(end_idx)
        self.text.focus_set()

        start_line = int(self.text.index(start_idx).split(".")[0])
        end_line = int(self.text.index("end_delete_mark").split(".")[0])
        total_lines = int(self.text.index("end-1c").split(".")[0])
        lo, hi = sorted((start_line, end_line))
        self.marked_lines.update(range(max(1, lo), min(total_lines, hi) + 1))
        self.marker_anchor = hi
        self._sync_locked_markers_cache()
        self._redraw_gutter()
        self._blink_f4_end(end_idx)

    def _blink_f4_end(self, end_idx, pulses_left=6):
        job = getattr(self, "_f4_blink_job", None)
        if job is not None and pulses_left == 6:
            try:
                self.root.after_cancel(job)
            except Exception:
                pass
            self._f4_blink_job = None

        accent = getattr(self, "skin", {}).get("accent", "#ffaa00")
        self.text.tag_configure("f4_end_blink", background=accent, foreground="#000000")
        self.text.tag_remove("f4_end_blink", "1.0", "end")

        if pulses_left <= 0:
            self._f4_blink_job = None
            return

        anchor = "end_delete_mark" if "end_delete_mark" in self.text.mark_names() else end_idx
        pos = self.text.index(anchor)
        prev_char = self.text.index(f"{pos}-1c") if self.text.compare(pos, ">", f"{pos.split('.')[0]}.0") else pos
        if pulses_left % 2 == 0 and self.text.compare(prev_char, "<", pos):
            self.text.tag_add("f4_end_blink", prev_char, pos)
            self.text.tag_raise("f4_end_blink")

        self._f4_blink_job = self.root.after(
            260,
            lambda: self._blink_f4_end(end_idx, pulses_left - 1),
        )

    def _delete_to_marked_end(self):
        if self._markers_locked() or getattr(self, "file_locked", False):
            return
        if "end_delete_mark" not in self.text.mark_names():
            return
        end_idx = self.text.index("end_delete_mark")
        rng = self._get_active_protected_range() if hasattr(self, "_get_active_protected_range") else None
        start_idx = rng[0] if rng else getattr(self, "_end_delete_anchor", None)
        if not start_idx:
            return
        if self.text.compare(start_idx, ">", end_idx):
            start_idx, end_idx = end_idx, start_idx
        if self.text.compare(start_idx, "==", end_idx):
            self.text.mark_unset("end_delete_mark")
            self._end_delete_anchor = None
            return
        self._push_undo_checkpoint("delete_marked_end")
        del_start = f"{start_idx.split('.')[0]}.0" if start_idx.endswith(".0") and end_idx.endswith(".end") else start_idx
        del_end = f"{end_idx}+1c" if del_start.endswith(".0") and self.text.compare(f"{end_idx}+1c", "<=", "end") else end_idx
        self.text.delete(del_start, del_end)
        self.text.mark_unset("end_delete_mark")
        self._end_delete_anchor = None
        if hasattr(self, "_clear_protected_highlight"):
            self._clear_protected_highlight()
        self._redraw_gutter()

    def _measure_gutter_text_width(self, sample):
        font_obj = getattr(self, "_gutter_font_obj", None)
        if font_obj is None or getattr(self, "_gutter_font_cache_key", None) != repr(self.gutter_font):
            try:
                import tkinter.font as tkfont
                font_obj = tkfont.Font(font=self.gutter_font)
                self._gutter_font_obj = font_obj
                self._gutter_font_cache_key = repr(self.gutter_font)
            except Exception:
                font_obj = None
        if font_obj is not None:
            return int(font_obj.measure(sample))
        size = self.gutter_font[1] if isinstance(self.gutter_font, (tuple, list)) and len(self.gutter_font) > 1 else 9
        return len(sample) * max(7, int(size))

    def _sync_gutter_width(self, total_lines, allow_shrink=True, force=False):
        total_lines = max(1, int(total_lines))
        compact = getattr(self, "gutter_compact_over_9k", False)
        if compact and total_lines > 9000:
            sample = ">9k"
        else:
            digits = max(2, len(str(total_lines)))
            sample = "9" * digits
        text_w = self._measure_gutter_text_width(sample)
        needed = max(26, text_w + 10)
        try:
            current = int(float(self.gutter.cget("width")))
        except Exception:
            current = int(self.gutter.winfo_reqwidth() or 26)
        if force or needed > current or (allow_shrink and needed != current):
            self.gutter.configure(width=needed)
            if self.gutter.winfo_manager():
                self.gutter.update_idletasks()
            return needed
        return current

    def _apply_gutter_over_9k_state(self):
        hide = bool(getattr(self, "gutter_compact_over_9k", False))
        if hide:
            if getattr(self, "gutter", None) and self.gutter.winfo_manager():
                self.gutter.pack_forget()
            if getattr(self, "gutter_divider", None) and self.gutter_divider.winfo_manager():
                self.gutter_divider.pack_forget()
        else:
            if getattr(self, "gutter", None) and not self.gutter.winfo_manager():
                self.gutter.pack(side="left", fill="y", before=self.bg_canvas)
            if getattr(self, "gutter_divider", None) and not self.gutter_divider.winfo_manager():
                self.gutter_divider.pack(side="left", fill="y", before=self.bg_canvas)
            total_lines = int(self.text.index("end-1c").split(".")[0])
            self._sync_gutter_width(total_lines, allow_shrink=True, force=True)
            self._redraw_gutter()
        if hasattr(self, "sync_toggle_lamps"):
            self.sync_toggle_lamps()
        elif hasattr(self, "gutter_9k_btn"):
            s = getattr(self, "skin", {})
            visible = not hide
            self.gutter_9k_btn.config(
                text=">9k",
                fg=s.get("accent", "#ffaa00") if visible else s.get("muted_fg", "#888888"),
                bg=s.get("bg_input", s.get("bg_panel", "#222222")) if visible else s.get("bg_panel", "#222222"),
            )

    def toggle_gutter_over_9k(self):
        self.gutter_compact_over_9k = not bool(getattr(self, "gutter_compact_over_9k", False))
        if hasattr(self, "settings") and isinstance(self.settings, dict):
            self.settings["gutter_compact_over_9k"] = self.gutter_compact_over_9k
            if hasattr(self, "_save_settings"):
                self._save_settings()
        self._apply_gutter_over_9k_state()

    def _redraw_gutter(self):
        s = self.skin
        self.gutter.delete("all")
        total_lines = int(self.text.index("end-1c").split(".")[0])
        gutter_w = self._sync_gutter_width(total_lines, allow_shrink=True)
        first_visible = int(self.text.index("@0,0").split(".")[0])
        last_visible = int(self.text.index(f"@0,{self.text.winfo_height()}").split(".")[0])
        compact = getattr(self, "gutter_compact_over_9k", False)
        for line_num in range(first_visible, min(last_visible + 1, total_lines + 1)):
            dline = self.text.dlineinfo(f"{line_num}.0")
            if dline is None:
                continue
            y, h = dline[1], dline[3]
            is_marked = line_num in self.marked_lines
            label = ">9k" if (compact and line_num > 9000) else str(line_num)
            self.gutter.create_text(
                gutter_w - 5,
                y + h // 2,
                text=label,
                anchor="e",
                fill=s["accent"] if is_marked else s["muted_fg"],
                font=self.gutter_font,
            )
        self._refresh_marker_tags()
        self._draw_bear_breadcrumb()