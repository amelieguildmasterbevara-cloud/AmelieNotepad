import tkinter as tk


class EditingMixin:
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
        sel_lbl = getattr(self, "sel_lbl", None)
        if sel_lbl is None:
            return
        try:
            if not sel_lbl.winfo_exists():
                return
            label = self._selection_counts_text()
            if label == getattr(self, "_last_status_right_label", None):
                return
            self._last_status_right_label = label
            s = self.skin
            if label:
                if not sel_lbl.winfo_ismapped():
                    sel_lbl.pack(side=tk.RIGHT, padx=(4, 6))
                sel_lbl.config(
                    text=label,
                    fg=s["accent"],
                    bg=s["bg_panel"],
                    bd=0,
                    highlightthickness=0,
                    relief=tk.FLAT,
                )
            elif sel_lbl.winfo_ismapped():
                sel_lbl.pack_forget()
        except Exception:
            pass

    def _on_text_yscroll(self, first, last):
        v_scroll = getattr(self, "v_scroll", None)
        if v_scroll is not None:
            try:
                v_scroll.set(first, last)
            except tk.TclError:
                pass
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
