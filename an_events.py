import time


class EventsMixin:
    def _play_undo_sound(self):
        try:
            import os
            import sys
            if sys.platform == "win32":
                import winsound
                wav_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "undo.wav")
                if os.path.isfile(wav_path):
                    winsound.PlaySound(wav_path, winsound.SND_FILENAME | winsound.SND_ASYNC | winsound.SND_NODEFAULT)
                else:
                    winsound.MessageBeep(winsound.MB_ICONASTERISK)
            else:
                self.root.bell()
        except Exception:
            pass

    def _bind_events(self):
        self.text.bind("<Control-d>", lambda e: "break")
        self.text.bind("<Control-D>", lambda e: "break")
        self.root.bind("<Control-z>", lambda e: (self._undo_checkpointed("Ctrl+Z"), self._play_undo_sound(), "break")[2])
        self.root.bind("<Control-Z>", lambda e: (self._undo_checkpointed("Ctrl+Z"), self._play_undo_sound(), "break")[2])
        self.root.bind("<Alt-z>", lambda e: (self._undo_checkpointed("Alt+Z"), self._play_undo_sound(), "break")[2])
        self.root.bind("<Alt-Z>", lambda e: (self._undo_checkpointed("Alt+Z"), self._play_undo_sound(), "break")[2])
        self.root.bind("<Control-o>", lambda e: (self.open_file_dialog(), "break")[1])
        self.root.bind("<Control-r>", lambda e: (self.restore_opened_version(), "break")[1])
        self.root.bind("<Control-R>", lambda e: (self.restore_opened_version(), "break")[1])
        self.root.bind("<Control-s>", lambda e: (self.save_file(silent=False), "break")[1])
        self.root.bind("<Control-S>", lambda e: (self.save_file(silent=False), "break")[1])
        self.root.bind_all("<Control-f>", self._on_ctrl_f, add="+")
        self.root.bind_all("<Control-F>", self._on_ctrl_f, add="+")
        self.root.bind_all("<Control-Key>", self._on_ctrl_key_fallback, add="+")
        self.root.bind("<Control-g>", lambda e: (self.toggle_goto(), "break")[1])
        self.root.bind("<Control-t>", lambda e: (self.toggle_topmost(), "break")[1])
        self.root.bind("<Control-a>", self._select_all_protected)
        self.root.bind("<Alt-a>", self._select_all_protected)
        self.root.bind("<Control-c>", self._copy_protected_or_sel)
        self.root.bind("<Control-x>", self._cut_protected_or_sel)
        self.root.bind("<Control-X>", self._cut_protected_or_sel)
        self.text.bind("<<Cut>>", self._cut_protected_or_sel)
        self.root.bind("<Escape>", self._on_escape)
        self.root.bind("<End>", self._on_end_close_cube3d)
        self.root.bind("<Configure>", self._schedule_geometry_save)
        self.root.bind("<Configure>", self._on_root_configure_reflow, add="+")
        self.root.bind("<FocusOut>", self._on_root_focus_out)
        self.root.bind("<FocusIn>", self._on_root_focus_in)

        for seq in ("<Double-Button-1>", "<Triple-Button-1>", "<B1-Motion>", "<B1-Leave>", "<B1-Enter>"):
            self.text.unbind_class("Text", seq)
        self.text.bind("<Shift-End>", self._select_to_line_end_protected)
        self.text.bind("<Shift-Home>", self._select_to_line_start_protected)
        self.text.bind("<<Paste>>", self._paste_replace_protected)
        self.text.bind("<Control-Shift-V>", lambda e: self._paste_replace_protected(e, force_exact=True))
        self.text.bind("<ButtonPress-1>", self._on_text_mouse_down)
        self.text.bind("<Double-Button-1>", self._on_text_double_click)
        self.text.bind("<Triple-Button-1>", lambda e: "break")
        self.text.bind("<B1-Motion>", self._on_text_mouse_drag)
        self.text.bind("<ButtonRelease-1>", self._on_text_mouse_up)
        self.text.bind("<Button-3>", lambda e: "break")
        self.bg_canvas.bind("<Button-3>", lambda e: "break")
        self.gutter.bind("<Button-3>", lambda e: "break")
        self.text.bind("<KeyPress>", self._on_text_key_press)
        self.text.bind("<KeyRelease>", self._on_text_key_release)
        self.text.bind("<Configure>", lambda e: self._redraw_gutter())
        self.text.bind("<MouseWheel>", self._on_text_mousewheel)
        self.gutter.bind("<MouseWheel>", self._on_text_mousewheel)
        self.gutter.bind("<Button-1>", self._on_gutter_click)
        self.gutter.bind("<Shift-Button-1>", self._on_gutter_shift_click)
        self.root.bind("<Control-m>", lambda e: (self._toggle_marker_at_cursor(), "break")[1])
        self.root.bind("<Control-Shift-M>", lambda e: (self._mark_range_to_cursor(), "break")[1])
        self.root.bind("<F4>", lambda e: (self._mark_end_from_protected_or_line(), "break")[1])
        self.root.bind("<Control-Alt-Delete>", lambda e: (self._delete_to_marked_end(), "break")[1])
        self.text.bind("<F2>", self._on_jump_marked_next)
        self.text.bind("<Shift-F2>", self._on_jump_marked_prev)
        self.root.bind_all("<F2>", self._on_jump_marked_next)
        self.root.bind_all("<Shift-F2>", self._on_jump_marked_prev)


        self.search_var.trace_add("write", lambda *_: self._schedule_search_update())
        self.text.bind("<Control-v>", self._paste_one_step)
        self.text.bind("<Control-V>", self._paste_one_step)
        self.search_entry.bind("<Control-f>", self._on_ctrl_f)
        self.search_entry.bind("<Control-F>", self._on_ctrl_f)
        self.search_entry.bind("<Control-v>", self._on_search_paste)
        self.search_entry.bind("<Control-V>", self._on_search_paste)
        self.search_entry.bind("<<Paste>>", self._on_search_paste)
        self.search_entry.bind("<Return>", self._on_search_return)
        self.search_entry.bind("<Shift-Return>", lambda e: (self.prev_match(), "break")[1])
        self.goto_entry.bind("<Return>", lambda e: (self.execute_goto(), "break")[1])

        self.root.bind("<" + "Map" + ">", self._on_window_map)
        self.root.protocol("WM_DELETE_WINDOW", self._on_exit_requested)

    def _on_root_focus_out(self, event):
        if event.widget is not self.root:
            return
        self.root.after(25, self._check_focus_lost)

    def _on_root_focus_in(self, event):
        if event.widget is not self.root:
            return
        self._refocus_pending = False
        self._focus_lost_at = 0.0
        now = time.monotonic()
        if self.always_on_top and now - getattr(self, "_last_topmost_at", 0.0) > 0.5:
            self._last_topmost_at = now
            self._set_win32_topmost(True)
        if self.search_bar.winfo_ismapped() or self.goto_bar.winfo_ismapped():
            return
        if self.protected_range and not self.text.tag_ranges("protected_hl"):
            self.root.after_idle(self._reapply_protected_highlight)

    def _check_focus_lost(self):
        try:
            if getattr(self, "is_dragging", False):
                return
            focus_widget = self.root.focus_get()
            display_focus = self.root.focus_displayof()
            if focus_widget is not None and display_focus is not None:
                return
            if focus_widget is None or display_focus is None:
                self._focus_lost_at = time.monotonic()
                self._refocus_pending = True
                self._stop_drag_scroll()
                self.is_dragging = False
                self.drag_anchor = None
                self._last_drag_idx = None
                self._drag_cleared_protected = False
                saved_range = self.protected_range
                if self.search_matches:
                    idx = self.current_match_idx if 0 <= self.current_match_idx < len(self.search_matches) else 0
                    self._last_search_match = self.search_matches[idx]
                query = self.search_var.get().strip()
                if query:
                    self._saved_search_query = query
                    if self.current_match_idx >= 0:
                        self._saved_search_idx = self.current_match_idx
                if saved_range:
                    self._apply_protected_highlight_blur()
                if self.search_bar.winfo_ismapped():
                    self.hide_search(restore_text_focus=False, clear_tags=False)
                if self.goto_bar.winfo_ismapped():
                    self.hide_goto(restore_text_focus=False)

                if saved_range:
                    self.protected_range = saved_range
                    self.root.after_idle(self._reapply_protected_highlight)
                if self.always_on_top:
                    self.root.attributes("-topmost", True)
                    self._set_win32_topmost(True)
        except Exception:
            pass

    def _on_escape(self, _event=None):
        if self.search_bar.winfo_ismapped() or self.goto_bar.winfo_ismapped():
            self.hide_search()
            self.hide_goto()
            return "break"
        if self.protected_range:
            self._clear_protected_highlight()
            return "break"

    def _on_end_close_cube3d(self, _event=None):
        win = getattr(self, "_cube3d_win", None)
        if win is not None:
            try:
                if win.winfo_exists():
                    job = getattr(win, "_cube3d_job", None)
                    if job is not None:
                        try:
                            win.after_cancel(job)
                        except Exception:
                            pass
                    win.destroy()
            except Exception:
                pass
            self._cube3d_win = None
            return "break"
