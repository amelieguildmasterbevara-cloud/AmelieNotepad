import tkinter as tk


class UiMixin:
    def _build_ui(self):

        s = self.skin

        edge_cfg = {"bg": s["bg_main"], "bd": 0, "highlightthickness": 0}
        self._edge_bars = {
            "n": tk.Frame(self.root, height=1, cursor="sb_v_double_arrow", **edge_cfg),
            "s": tk.Frame(self.root, height=1, cursor="sb_v_double_arrow", **edge_cfg),
            "w": tk.Frame(self.root, width=1, cursor="sb_h_double_arrow", **edge_cfg),
            "e": tk.Frame(self.root, width=1, cursor="sb_h_double_arrow", **edge_cfg),
        }
        self._edge_bars["n"].pack(side=tk.TOP, fill=tk.X)
        self._edge_bars["s"].pack(side=tk.BOTTOM, fill=tk.X)
        self._edge_bars["w"].pack(side=tk.LEFT, fill=tk.Y)
        self._edge_bars["e"].pack(side=tk.RIGHT, fill=tk.Y)

        corner_size = 6
        self._corner_bars = {
            "nw": tk.Frame(self.root, width=corner_size, height=corner_size, cursor="size_nw_se", **edge_cfg),
            "ne": tk.Frame(self.root, width=corner_size, height=corner_size, cursor="size_ne_sw", **edge_cfg),
            "sw": tk.Frame(self.root, width=corner_size, height=corner_size, cursor="size_ne_sw", **edge_cfg),
            "se": tk.Frame(self.root, width=corner_size, height=corner_size, cursor="size_nw_se", **edge_cfg),
        }
        self._corner_bars["nw"].place(relx=0.0, rely=0.0, anchor="nw")
        self._corner_bars["ne"].place(relx=1.0, rely=0.0, anchor="ne")
        self._corner_bars["sw"].place(relx=0.0, rely=1.0, anchor="sw")
        self._corner_bars["se"].place(relx=1.0, rely=1.0, anchor="se")
        for corner, bar in self._corner_bars.items():
            bar.lift()
            bar.bind("<ButtonPress-1>", lambda e, k=corner: (self._begin_edge_resize(k, e), e.widget.grab_set())[0])
            bar.bind("<B1-Motion>", self._drag_edge_resize)
            bar.bind("<ButtonRelease-1>", self._end_edge_resize)

        for edge, bar in self._edge_bars.items():
            bar.bind("<ButtonPress-1>", lambda e, k=edge: (self._begin_edge_resize(k, e), e.widget.grab_set())[0])
            bar.bind("<B1-Motion>", self._drag_edge_resize)
            bar.bind("<ButtonRelease-1>", self._end_edge_resize)

        self.outer_frame = tk.Frame(self.root, bg=s["bg_main"], bd=0, highlightthickness=0)
        self.outer_frame.pack(fill=tk.BOTH, expand=True, padx=0, pady=0)

        self.title_bar = tk.Frame(self.outer_frame, bg=s["bg_panel"], height=30)
        self.title_bar.pack(side=tk.TOP, fill=tk.X)
        self.title_bar.pack_propagate(False)

        self.title_logo_lbl = None
        if getattr(self, "_title_logo_icon", None):
            self.title_logo_lbl = tk.Label(
                self.title_bar,
                image=self._title_logo_icon,
                bg=s["bg_panel"],
                cursor="fleur",
            )
            self.title_logo_lbl.pack(side=tk.LEFT, padx=(10, 0))

        self.title_lbl = tk.Label(
            self.title_bar,
            text="AMELIE // DESKTOP WORKSPACE",
            bg=s["bg_panel"],
            fg=s["accent"],
            font=s["ui_font_bold"],
            cursor="fleur",
        )
        self.title_lbl.pack(side=tk.LEFT, padx=(6, 10))

        self.lock_btn = tk.Button(
            self.title_bar,
            text="\U0001f513",
            command=self.toggle_file_lock,
            bg=s["bg_panel"],
            fg=s["muted_fg"],
            activebackground=s["bg_input"],
            activeforeground=s["accent"],
            bd=0,
            padx=6,
            pady=0,
            font=("Segoe UI Emoji", 10),
            cursor="hand2",
        )
        self.lock_btn.pack(side=tk.LEFT, padx=(0, 6), pady=(0, 6), anchor="n")

        top_action_style = {
            "bg": s["bg_panel"],
            "fg": s["text_fg"],
            "activebackground": s["bg_input"],
            "activeforeground": s["accent"],
            "bd": 0,
            "padx": 8,
            "pady": 1,
            "font": s["ui_font"],
            "cursor": "hand2",
        }
        self.skin_btn = tk.Button(
            self.title_bar,
            text="Skins",
            command=self._show_skin_menu,
            **top_action_style,
        )
        self.skin_btn.pack(side=tk.LEFT, padx=(0, 4))

        self.save_as_btn = tk.Button(
            self.title_bar,
            text="Save As",
            command=self.save_as_file,
            **top_action_style,
        )
        self.save_as_btn.pack(side=tk.LEFT, padx=(0, 4))

        self.opacity_btn = tk.Button(
            self.title_bar,
            text=f"{int(round(self.opacity * 100))}%",
            command=self.cycle_opacity,
            **top_action_style,
        )
        self.opacity_btn.pack(side=tk.LEFT, padx=(0, 4))

        win_btn_style = {
            "bg": s["bg_panel"],
            "fg": s["title_fg"],
            "activebackground": s["bg_input"],
            "activeforeground": s["accent"],
            "bd": 0,
            "padx": 10,
            "pady": 2,
            "font": s["ui_font_bold"],
            "cursor": "hand2",
        }
        self.close_win_btn = tk.Button(self.title_bar, text="\u2715", command=self._on_exit_requested, **win_btn_style)
        self.close_win_btn.pack(side=tk.RIGHT)
        self.min_win_btn = tk.Button(self.title_bar, text="\u2014", command=self._minimize_window, **win_btn_style)
        self.min_win_btn.pack(side=tk.RIGHT)
        self.cube2_btn = tk.Button(
            self.title_bar,
            text="C2",
            command=lambda: self._switch_cube_indicator("cube2"),
            **win_btn_style,
        )
        self.cube2_btn.bind("<Button-3>", lambda _e: (self._switch_cube_indicator("cube2"), self.open_cube2_3d_window(), "break")[2])
        self.cube2_btn.bind("<Button-2>", lambda _e: (self._switch_cube_indicator("cube2"), self.open_cube2_3d_window(), "break")[2])
        self.cube2_btn.pack(side=tk.RIGHT, padx=(1, 6))
        self.cube1_btn = tk.Button(
            self.title_bar,
            text="C1",
            command=lambda: self._switch_cube_indicator("cube1"),
            **win_btn_style,
        )
        self.cube1_btn.pack(side=tk.RIGHT, padx=(0, 1))

        self.top_bar = tk.Frame(self.outer_frame, bg=s["bg_panel"], height=34)
        self.top_bar.pack(side=tk.TOP, fill=tk.X)
        self.top_bar.pack_propagate(False)

        self.top_border = tk.Frame(self.outer_frame, bg=s["border"], height=1)

        btn_style = {
            "bg": s["bg_panel"],
            "fg": s["text_fg"],
            "activebackground": s["bg_input"],
            "activeforeground": s["accent"],
            "bd": 0,
            "padx": 9,
            "pady": 4,
            "font": s["ui_font"],
            "cursor": "hand2",
        }

        self.top_buttons = []

        self.primary_taskbar = tk.Frame(self.top_bar, bg=s["bg_panel"])
        self.primary_taskbar.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(6, 4))

        self.gutter_compact_over_9k = bool(
            getattr(self, "settings", {}).get("gutter_compact_over_9k", False)
        )
        self.bear_stack = tk.Frame(self.top_bar, bg=s["bg_panel"])
        self.bear_stack.pack(side=tk.RIGHT, padx=(2, 6))

        self.bear_toggle_btn = tk.Button(
            self.bear_stack,
            text="Bear: ON" if self.bear_toggle_on else "Bear: OFF",
            command=self._toggle_bear_in_editor,
            **btn_style,
        )
        self.bear_toggle_btn.pack(side=tk.TOP)

        self.gutter_9k_btn = tk.Button(
            self.bear_stack,
            text=">9k",
            command=self.toggle_gutter_over_9k,
            bg=s["bg_panel"],
            fg=s["muted_fg"],
            activebackground=s["bg_input"],
            activeforeground=s["accent"],
            bd=0,
            padx=6,
            pady=0,
            font=s["ui_font"],
            cursor="hand2",
        )
        self.gutter_9k_btn.pack(side=tk.TOP)

        self.pin_stack = tk.Frame(self.top_bar, bg=s["bg_panel"])
        self.pin_stack.pack(side=tk.RIGHT, padx=2)

        self.pin_btn = tk.Button(self.pin_stack, text="Pin: ON", command=self.toggle_topmost, **btn_style)
        self.pin_btn.pack(side=tk.TOP)

        self.scrollbars_88_enabled = bool(
            getattr(self, "settings", {}).get("scrollbars_88_enabled", False)
        )
        self.scroll_88_btn = tk.Button(
            self.pin_stack,
            text="/ 88",
            command=self.toggle_scrollbars_88,
            bg=s["bg_panel"],
            fg=s["muted_fg"],
            activebackground=s["bg_input"],
            activeforeground=s["accent"],
            bd=0,
            padx=6,
            pady=0,
            font=s["ui_font"],
            cursor="hand2",
        )
        self.scroll_88_btn.pack(side=tk.TOP)

        self.top_hint = tk.Label(self.top_bar, text="", bg=s["bg_panel"], fg=s["muted_fg"], font=s["ui_font"])
        self.top_hint.pack(side=tk.RIGHT, padx=4)

        self.sel_lbl = tk.Label(self.top_bar, text="", bg=s["bg_panel"], fg=s["accent"], font=s["ui_font_bold"])
        self.sel_lbl.pack(side=tk.RIGHT, padx=(4, 6))

        self.search_bar = tk.Frame(self.outer_frame, bg=s["bg_panel"])
        self.search_border = tk.Frame(self.outer_frame, bg=s["border"], height=1)

        self.search_lbl = tk.Label(self.search_bar, text="Find:", bg=s["bg_panel"], fg=s["accent"], font=s["ui_font_bold"])
        self.search_lbl.pack(side=tk.LEFT, padx=(10, 4), pady=4)

        self.search_var = tk.StringVar()
        self.search_entry = tk.Entry(
            self.search_bar, textvariable=self.search_var, exportselection=False,
            bg=s["bg_input"], fg=s["text_fg"], insertbackground=s["accent"], insertwidth=3, selectbackground=s["highlight_bg"], selectforeground=s["highlight_fg"],
            relief=tk.FLAT, font=s["ui_font"], width=26,
        )
        self.search_entry.pack(side=tk.LEFT, padx=4, pady=4, ipady=2)

        self.search_prev_btn = tk.Button(self.search_bar, text="Prev", command=self.prev_match, **btn_style)
        self.search_prev_btn.pack(side=tk.LEFT, padx=1)
        self.search_next_btn = tk.Button(self.search_bar, text="Next", command=self.next_match, **btn_style)
        self.search_next_btn.pack(side=tk.LEFT, padx=1)

        self.search_count_lbl = tk.Label(self.search_bar, text="0 matches", bg=s["bg_panel"], fg=s["muted_fg"], font=s["ui_font"])
        self.search_count_lbl.pack(side=tk.LEFT, padx=6)


        self.search_close_btn = tk.Button(self.search_bar, text="\u2715", command=self.hide_search, **btn_style)
        self.search_close_btn.pack(side=tk.RIGHT, padx=6)

        self.goto_bar = tk.Frame(self.outer_frame, bg=s["bg_panel"])
        self.goto_border = tk.Frame(self.outer_frame, bg=s["border"], height=1)

        self.goto_lbl = tk.Label(self.goto_bar, text="Go to line:", bg=s["bg_panel"], fg=s["accent"], font=s["ui_font_bold"])
        self.goto_lbl.pack(side=tk.LEFT, padx=(10, 4), pady=4)

        self.goto_var = tk.StringVar()
        self.goto_entry = tk.Entry(
            self.goto_bar, textvariable=self.goto_var, exportselection=False,
            bg=s["bg_input"], fg=s["text_fg"], insertbackground=s["accent"],
            selectbackground=s["highlight_bg"], selectforeground=s["highlight_fg"],
            relief=tk.FLAT, font=s["ui_font"], width=12,
        )
        self.goto_entry.pack(side=tk.LEFT, padx=4, pady=4, ipady=2)

        self.goto_jump_btn = tk.Button(self.goto_bar, text="Jump", command=self.execute_goto, **btn_style)
        self.goto_jump_btn.pack(side=tk.LEFT, padx=2)
        self.goto_close_btn = tk.Button(self.goto_bar, text="\u2715", command=self.hide_goto, **btn_style)
        self.goto_close_btn.pack(side=tk.RIGHT, padx=6)

        self.editor_container = tk.Frame(self.outer_frame, bg=s["bg_main"])
        self.editor_container.pack(side=tk.TOP, fill=tk.BOTH, expand=True)

        self.gutter = tk.Canvas(self.editor_container, width=26, bg=s["gutter_bg"], highlightthickness=0, bd=0)
        self.gutter.pack(side=tk.LEFT, fill=tk.Y)

        self.gutter_divider = tk.Frame(self.editor_container, bg=s["gutter_divider"], width=1)
        self.gutter_divider.pack(side=tk.LEFT, fill=tk.Y)

        self.bg_canvas = tk.Canvas(
            self.editor_container, bg=s["bg_main"], bd=0, highlightthickness=0
        )
        self.bg_canvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

        self.text = tk.Text(
            self.bg_canvas, bg=s["bg_main"], fg=s["text_fg"], exportselection=False,
            insertbackground=s["accent"], insertwidth=4, selectbackground=s["highlight_bg"],
            selectforeground=s["highlight_fg"], font=self.editor_font,
            spacing1=s["line_spacing"], spacing3=s["line_spacing"],
          undo=True, autoseparators=False, maxundo=-1, wrap=tk.NONE, bd=0,
          highlightthickness=0, selectborderwidth=0, padx=10, pady=8,
            yscrollcommand=self._on_text_yscroll,
        )
        self._text_win_id = self.bg_canvas.create_window(0, 0, window=self.text, anchor="nw")
        self.bg_canvas.bind("<Configure>", self._sync_bg_canvas)

        self._scroll_style_name = "Amelie.Vertical.TScrollbar"
        self._hscroll_style_name = "Amelie.Horizontal.TScrollbar"
        try:
            from tkinter import ttk
            self._ttk = ttk
            self.v_scroll = ttk.Scrollbar(
                self.editor_container,
                orient=tk.VERTICAL,
                command=self.text.yview,
                style=self._scroll_style_name,
            )
            self.h_scroll = ttk.Scrollbar(
                self.editor_container,
                orient=tk.HORIZONTAL,
                command=self.text.xview,
                style=self._hscroll_style_name,
            )
        except Exception:
            self._ttk = None
            self.v_scroll = tk.Scrollbar(self.editor_container, orient=tk.VERTICAL, command=self.text.yview)
            self.h_scroll = tk.Scrollbar(self.editor_container, orient=tk.HORIZONTAL, command=self.text.xview)

        if self._bear_btn_icon:
            self.floating_bear = tk.Label(self.editor_container, image=self._bear_btn_icon, bg=s["bg_panel"], bd=1, relief=tk.SOLID, cursor="hand2")
        else:
            self.floating_bear = tk.Label(self.editor_container, text="\U0001f9f8", bg=s["bg_panel"], fg=s["accent"], font=("Segoe UI Emoji", 14), bd=1, relief=tk.SOLID, cursor="hand2")
        self.floating_bear.bind("<ButtonPress-1>", self._on_bear_press_capture)
        for seq in ("<ButtonRelease-1>", "<B1-Motion>"):
            self.floating_bear.bind(seq, self._focus_editor_only)
        self.floating_bear.bind("<Double-Button-1>", lambda e: (self._open_search_bar_internal(), "break")[1])
        self.floating_bear.bind("<Button-3>", lambda e: self.return_to_last_click(), add="+")
        self._md_viewer_win = None


        if self.bear_toggle_on:
            self.floating_bear.place(relx=1.0, x=-34, y=10, anchor="ne")
            self.floating_bear.lift()

        for widget in (self.title_bar, self.title_lbl):
            widget.bind("<ButtonPress-1>", self._start_window_drag)
            widget.bind("<B1-Motion>", self._on_window_drag)
            widget.bind("<ButtonRelease-1>", self._stop_window_drag)

        if hasattr(self, "_apply_gutter_over_9k_state"):
            self.root.after_idle(self._apply_gutter_over_9k_state)
        if self.scrollbars_88_enabled:
            self.root.after_idle(self._apply_saved_scrollbars_88)

    def _apply_scrollbar_skin_88(self):
        ttk = getattr(self, "_ttk", None)
        if ttk is None:
            return
        s = self.skin
        trough = s.get("gutter_bg", s.get("bg_panel", "#1a1426"))
        thumb = s.get("border", s.get("accent", "#6d4aff"))
        thumb_active = s.get("accent", thumb)
        style = ttk.Style(self.root)
        try:
            style.theme_use("clam")
        except Exception:
            pass
        for name, layout_orient in (
            (getattr(self, "_scroll_style_name", "Amelie.Vertical.TScrollbar"), "v"),
            (getattr(self, "_hscroll_style_name", "Amelie.Horizontal.TScrollbar"), "h"),
        ):
            style.configure(
                name,
                troughcolor=trough,
                background=thumb,
                darkcolor=trough,
                lightcolor=trough,
                bordercolor=trough,
                arrowcolor=s.get("muted_fg", thumb_active),
                relief="flat",
            )
            style.map(
                name,
                background=[("active", thumb_active), ("pressed", thumb_active)],
            )

    def _on_text_yscroll_88(self, first, last):
        v_scroll = getattr(self, "v_scroll", None)
        if v_scroll is not None and v_scroll.winfo_exists() and v_scroll.winfo_manager():
            try:
                v_scroll.set(first, last)
            except Exception:
                pass
        if hasattr(self, "_on_text_yscroll"):
            self._on_text_yscroll(first, last)

    def _refresh_scroll_88_style(self):
        btn = getattr(self, "scroll_88_btn", None)
        if btn is None or not btn.winfo_exists():
            return
        s = self.skin
        active = bool(getattr(self, "scrollbars_88_enabled", False))
        if hasattr(self, "_style_lamp_button"):
            self._style_lamp_button(btn, "/ 88", active)
        else:
            btn.config(
                text="/ 88",
                fg=s["accent"] if active else s["muted_fg"],
                bg=s["bg_input"] if active else s["bg_panel"],
                activebackground=s["bg_input"],
                activeforeground=s["accent"],
                highlightthickness=0,
            )
        self._apply_scrollbar_skin_88()
    def _apply_saved_scrollbars_88(self):
        self._apply_scrollbar_skin_88()
        v_scroll = getattr(self, "v_scroll", None)
        h_scroll = getattr(self, "h_scroll", None)
        if v_scroll is not None and v_scroll.winfo_exists():
            v_scroll.pack(side=tk.RIGHT, fill=tk.Y)
        if h_scroll is not None and h_scroll.winfo_exists():
            h_scroll.pack(side=tk.BOTTOM, fill=tk.X, before=self.gutter)
        self.text.configure(
            yscrollcommand=self._on_text_yscroll_88,
            xscrollcommand=h_scroll.set if h_scroll else "",
        )
        if hasattr(self, "sync_toggle_lamps"):
            self.sync_toggle_lamps()
        else:
            self._refresh_scroll_88_style()

    def toggle_scrollbars_88(self):
        self.scrollbars_88_enabled = not bool(getattr(self, "scrollbars_88_enabled", False))
        active = self.scrollbars_88_enabled
        v_scroll = getattr(self, "v_scroll", None)
        h_scroll = getattr(self, "h_scroll", None)

        if active:
            self._apply_scrollbar_skin_88()
            if v_scroll is not None and v_scroll.winfo_exists():
                v_scroll.pack(side=tk.RIGHT, fill=tk.Y)
            if h_scroll is not None and h_scroll.winfo_exists():
                h_scroll.pack(side=tk.BOTTOM, fill=tk.X, before=self.gutter)
            self.text.configure(
                yscrollcommand=self._on_text_yscroll_88,
                xscrollcommand=h_scroll.set if h_scroll else "",
            )
        else:
            if v_scroll is not None and v_scroll.winfo_exists():
                v_scroll.pack_forget()
            if h_scroll is not None and h_scroll.winfo_exists():
                h_scroll.pack_forget()
            self.text.configure(yscrollcommand=self._on_text_yscroll, xscrollcommand="")

        self._refresh_scroll_88_style()
        if hasattr(self, "settings") and isinstance(self.settings, dict):
            self.settings["scrollbars_88_enabled"] = bool(self.scrollbars_88_enabled)
        if hasattr(self, "_save_settings"):
            self._save_settings()
        if hasattr(self, "_schedule_gutter_redraw"):
            self._schedule_gutter_redraw()
