import sys
import tkinter as tk


class ProtectedMixin:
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
        at_right_edge = (
            x >= self.text.winfo_width() - 1
            or (getattr(self, "drag_last_x", x) >= self.text.winfo_width() - 10 and self.text.xview()[1] >= 0.999)
        )
        if at_right_edge:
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
            if self.protected_range:
                p_start, p_end = self.protected_range
                self.text.tag_remove("protected_hl", p_start, p_end)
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
        step_x = max(-14, min(14, int(edge_dx * 0.06) + (3 if edge_dx > 0 else (-3 if edge_dx < 0 else 0))))
        step_y = max(-12, min(12, int(edge_dy * 0.071) + (2 if edge_dy > 0 else (-2 if edge_dy < 0 else 0))))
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

        # Double-click promotes search matches so single-click drag stays normal.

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

    def _on_text_double_click(self, event):
        clicked_idx = self.text.index(f"@{event.x},{event.y}")
        if event.x >= self.text.winfo_width() - 4:
            line_no = clicked_idx.split(".")[0]
            clicked_idx = self.text.index(f"{line_no}.end")

        matches = getattr(self, "search_matches", None) or []
        for i, (match_start, match_end) in enumerate(matches):
            if self.text.compare(match_start, "<=", clicked_idx) and self.text.compare(clicked_idx, "<", match_end):
                self.text.tag_remove("search_hit", match_start, match_end)
                self.text.tag_remove("search_active", match_start, match_end)
                self.search_matches.pop(i)
                self.current_match_idx = -1
                self._last_search_match = None
                self.is_dragging = False
                self.drag_anchor = None
                self._last_drag_idx = None
                self._last_sel_range = (None, None)
                self._drag_cleared_protected = False
                self._apply_protected_range(match_start, match_end)
                self.text.mark_set("insert", match_start)
                self.root.after_idle(self._reapply_protected_highlight)
                self._update_cursor_status()
                return "break"
        return "break"
