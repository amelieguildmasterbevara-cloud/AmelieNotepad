import re
import threading
import time
import tkinter as tk
from an_skins import UNIVERSAL_SEARCH_MISMATCH


class SearchMixin:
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
            prev_matches = self.search_matches
            prev_idx = self.current_match_idx
            query = self.search_var.get().strip()
            if query:
                self._saved_search_query = query
                if prev_idx >= 0:
                    self._saved_search_idx = prev_idx
                elif prev_matches:
                    self._saved_search_idx = 0
            self.search_matches = []
            self.current_match_idx = -1
            self.search_count_lbl.config(text="0 matches")
            
            self.search_var.set("")
        if restore_text_focus:
            self.text.focus_set()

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
        if not self.search_bar.winfo_ismapped():
            self._push_bear_return_checkpoint()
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
        self.root.after_idle(
            lambda: (
                self.search_entry.winfo_exists()
                and getattr(self, "_search_loading_text", None) is None
                and (
                    self.search_entry.select_range(0, tk.END),
                    self.search_entry.icursor(tk.END),
                )
            )
        )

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

    def _set_search_loading_state(self, loading, query=""):
        bar = getattr(self, "search_bar", None)
        if bar is None or not bar.winfo_exists():
            return
        entry = getattr(self, "search_entry", None)
        if loading:
            label = "Searching..." if len(query) < 2000 else f"Searching ({len(query)} chars)..."
            self._search_loading_text = label
            self._search_loading_query = query
            self.search_count_lbl.config(text=label)
            self._search_setting_loading_text = True
            try:
                self.search_var.set(label)
                if entry is not None and entry.winfo_exists():
                    entry.configure(state="readonly")
                bar.update_idletasks()
            finally:
                self._search_setting_loading_text = False
        else:
            loading_text = getattr(self, "_search_loading_text", None)
            saved_query = getattr(self, "_search_loading_query", None)
            self._search_loading_text = None
            self._search_loading_query = None
            if entry is not None and entry.winfo_exists():
                entry.configure(state=tk.NORMAL)
            if saved_query is not None and self.search_var.get() == loading_text:
                self._search_setting_loading_text = True
                try:
                    self.search_var.set(saved_query)
                    if entry is not None and entry.winfo_exists():
                        entry.icursor(tk.END)
                        entry.selection_range(0, tk.END)
                finally:
                    self._search_setting_loading_text = False

    def _scan_allaround_snapshot(self, raw, query, max_matches=2000, time_budget_sec=0.25):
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
        end_clamp = f"{line}.{col}"

        for i, m in enumerate(pattern.finditer(norm_text)):
            if (i & 63) == 0 and time.monotonic() > deadline:
                capped = True
                break
            start_i, end_i = m.start(), m.end()
            if start_i >= len(index_map):
                break
            start_tk = index_map[start_i]
            end_tk = index_map[end_i] if end_i < len(index_map) else end_clamp
            matches.append((start_tk, end_tk))
            if len(matches) >= max_matches:
                capped = True
                break

        return matches, capped

    def _finalize_search_matches_async(self, gen, max_matches, matches, capped):
        if gen != getattr(self, "_search_gen", 0):
            return
        s = self.skin
        try:
            if not self.search_bar.winfo_exists() or not self.search_bar.winfo_ismapped():
                return
            self.search_matches = matches
            for pos, end_pos in self.search_matches:
                self.text.tag_add("search_hit", pos, end_pos)

            count = len(self.search_matches)
            self._search_capped = bool(capped or count >= max_matches)
            suffix = "+" if self._search_capped else ""
            if count == 0:
                self.search_count_lbl.config(text="0 matches")
            elif count == 1 and not suffix:
                self.search_count_lbl.config(text="1 match")
            else:
                cur = max(1, self.current_match_idx + 1)
                self.search_count_lbl.config(text=f"{cur} / {count}{suffix} matches")
            core_key = self._active_core_key() if hasattr(self, "_active_core_key") else getattr(self, "_active_cube", "cube1")
            lit_hex, dim_hex = self.CORE_COLORS.get(core_key, (s["highlight_bg"], s["highlight_fg"]))
            self.text.tag_configure("search_hit", background=s["search_hit_bg"], foreground=s["search_hit_fg"], underline=0)
            active_bg, active_fg = (s["search_active_bg"], s["search_active_fg"]) if core_key == "cube1" else (lit_hex, dim_hex)
            self.text.tag_configure("search_active", background=active_bg, foreground=active_fg, underline=0)
            self.text.tag_lower("search_hit")
            self.text.tag_lower("search_active")
            self.text.tag_lower("marked_line")
            self.text.tag_configure("search_mismatch_bright", **UNIVERSAL_SEARCH_MISMATCH["bright_red_violet"])
            self.text.tag_configure("search_mismatch_dim", **UNIVERSAL_SEARCH_MISMATCH["frog_green_dim"])
            self.text.tag_raise("search_mismatch_bright")
            self.text.tag_raise("search_mismatch_dim")
            self.text.tag_raise("protected_hl")
            if self.search_matches:
                saved_idx = getattr(self, "_saved_search_idx", -1)
                if saved_idx >= 0:
                    self.current_match_idx = min(saved_idx, len(self.search_matches) - 1)
                    self._saved_search_idx = -1
                elif self.current_match_idx < 0:
                    self.current_match_idx = 0
                self._highlight_active_match()
                self._update_search_counter_label()
        finally:
            self._set_search_loading_state(False)
            if self.search_count_lbl.winfo_exists() and self.search_count_lbl.cget("text").startswith("Searching"):
                self.search_count_lbl.config(text="0 matches")

    def _schedule_search_update(self, delay_ms=140):
        if getattr(self, "_search_setting_loading_text", False):
            return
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
        if not query or query == getattr(self, "_search_loading_text", None):
            if getattr(self, "_search_loading_query", None):
                query = self._search_loading_query
            else:
                self.search_count_lbl.config(text="0 matches")
                return

        self._set_search_loading_state(True, query)
        raw_snapshot = self.text.get("1.0", "end-1c")
        max_matches = 2000

        def _worker():
            matches, capped = self._scan_allaround_snapshot(
                raw_snapshot, query, max_matches=max_matches, time_budget_sec=0.25
            )
            try:
                self.root.after(
                    0,
                    lambda m=matches, c=capped: self._finalize_search_matches_async(gen, max_matches, m, c),
                )
            except Exception:
                pass

        threading.Thread(target=_worker, daemon=True).start()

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
        self._bear_return_target = (
            self.text.index("insert"),
            self.protected_range,
            self.text.yview()[0],
        )
        total_lines = int(self.text.index("end-1c").split(".")[0])
        target = max(1, min(line_num, total_lines))
        idx = f"{target}.0"
        self.text.mark_set("insert", idx)
        self.root.update_idletasks()
        self.text.yview_moveto(max(0.0, (target - 3) / max(1, total_lines)))
        self.text.see(idx)
        self._redraw_gutter()
        self._update_cursor_status()
