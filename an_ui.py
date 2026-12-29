import tkinter as tk
from an_scrollbar import SkinScrollbar


class UiMixin:
    def _build_ui(self):

        s = self.skin

        edge_cfg = {"bg": s["border"], "bd": 0, "highlightthickness": 0}
        self._edge_bars = {
            "n": tk.Frame(self.root, height=1, cursor="sb_v_double_arrow", **edge_cfg),
            "s": tk.Frame(self.root, height=2, cursor="sb_v_double_arrow", **edge_cfg),
            "w": tk.Frame(self.root, width=2, cursor="sb_h_double_arrow", **edge_cfg),
            "e": tk.Frame(self.root, width=2, cursor="sb_h_double_arrow", **edge_cfg),
        }
        self._edge_bars["n"].pack(side=tk.TOP, fill=tk.X)
        self._edge_bars["s"].pack(side=tk.BOTTOM, fill=tk.X)
        self._edge_bars["w"].pack(side=tk.LEFT, fill=tk.Y)
        self._edge_bars["e"].pack(side=tk.RIGHT, fill=tk.Y)

        for edge, bar in self._edge_bars.items():
            bar.bind("<ButtonPress-1>", lambda e, k=edge: (self._begin_edge_resize(k, e), e.widget.grab_set())[0])
            bar.bind("<B1-Motion>", self._drag_edge_resize)
            bar.bind("<ButtonRelease-1>", lambda e: (e.widget.grab_release(), self._end_edge_resize(e))[1])

        self.outer_frame = tk.Frame(self.root, bg=s["border"], bd=0, highlightthickness=0)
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
            text=f"Skin: {s['label']}",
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
            text=f"See-Through: {int(round(self.opacity * 100))}%",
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

        self.bear_toggle_btn = tk.Button(
            self.top_bar,
            text="Bear: ON" if self.bear_toggle_on else "Bear: OFF",
            command=self._toggle_bear_in_editor,
            **btn_style,
        )
        self.bear_toggle_btn.pack(side=tk.RIGHT, padx=(2, 6))

        self.pin_btn = tk.Button(self.top_bar, text="Pin: ON", command=self.toggle_topmost, **btn_style)
        self.pin_btn.pack(side=tk.RIGHT, padx=2)

        self.top_hint = tk.Label(self.top_bar, text="", bg=s["bg_panel"], fg=s["muted_fg"], font=s["ui_font"])
        self.top_hint.pack(side=tk.RIGHT, padx=4)

        self.search_bar = tk.Frame(self.outer_frame, bg=s["bg_panel"])
        self.search_border = tk.Frame(self.outer_frame, bg=s["border"], height=1)

        self.search_lbl = tk.Label(self.search_bar, text="Find:", bg=s["bg_panel"], fg=s["accent"], font=s["ui_font_bold"])
        self.search_lbl.pack(side=tk.LEFT, padx=(10, 4), pady=4)

        self.search_var = tk.StringVar()
        self.search_entry = tk.Entry(
            self.search_bar, textvariable=self.search_var, exportselection=False,
            bg=s["bg_input"], fg=s["text_fg"], insertbackground=s["accent"],
            selectbackground=s["highlight_bg"], selectforeground=s["highlight_fg"],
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

        self.bottom_border = tk.Frame(self.outer_frame, bg=s["border"], height=1)
        self.bottom_border.pack(side=tk.BOTTOM, fill=tk.X)

        self.status_bar = tk.Frame(self.outer_frame, bg=s["bg_panel"], height=24)
        self.status_bar.pack(side=tk.BOTTOM, fill=tk.X)
        self.status_bar.pack_propagate(False)

        self.status_icon_lbl = None
        if self._status_icon:
            self.status_icon_lbl = tk.Label(self.status_bar, image=self._status_icon, bg=s["bg_panel"])
            self.status_icon_lbl.pack(side=tk.LEFT, padx=(8, 4))

        self.status_left = tk.Label(self.status_bar, text="AmelieNotepad", bg=s["bg_panel"], fg=s["accent"], font=s["ui_font_bold"])
        self.status_left.pack(side=tk.LEFT, padx=(2, 8))

        self.status_right = tk.Label(self.status_bar, text="", bg=s["bg_panel"], fg=s["text_fg"], font=s["ui_font"])
        self.status_right.pack(side=tk.RIGHT, padx=10)

        self.editor_container = tk.Frame(self.outer_frame, bg=s["bg_main"])
        self.editor_container.pack(side=tk.TOP, fill=tk.BOTH, expand=True)

        self.gutter = tk.Canvas(self.editor_container, width=66, bg=s["gutter_bg"], highlightthickness=0, bd=0)
        self.gutter.pack(side=tk.LEFT, fill=tk.Y)

        self.gutter_divider = tk.Frame(self.editor_container, bg=s["gutter_divider"], width=1)
        self.gutter_divider.pack(side=tk.LEFT, fill=tk.Y)

        self.v_scroll = SkinScrollbar(self.editor_container, orient=tk.VERTICAL)
        self.v_scroll.pack(side=tk.RIGHT, fill=tk.Y)

        self.h_scroll = SkinScrollbar(self.editor_container, orient=tk.HORIZONTAL)
        self.h_scroll.pack(side=tk.BOTTOM, fill=tk.X)

        self.bg_canvas = tk.Canvas(
            self.editor_container, bg=s["bg_main"], bd=0, highlightthickness=0
        )
        self.bg_canvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

        self.text = tk.Text(
            self.bg_canvas, bg=s["bg_main"], fg=s["text_fg"], exportselection=False,
            insertbackground=s["accent"], insertwidth=2, selectbackground=s["highlight_bg"],
            selectforeground=s["highlight_fg"], font=self.editor_font,
            spacing1=s["line_spacing"], spacing3=s["line_spacing"],
          undo=True, autoseparators=False, maxundo=-1, wrap=tk.NONE, bd=0,
          highlightthickness=0, selectborderwidth=0, padx=10, pady=8,
            yscrollcommand=self._on_text_yscroll, xscrollcommand=self.h_scroll.set,
        )
        self._text_win_id = self.bg_canvas.create_window(0, 0, window=self.text, anchor="nw")
        self.bg_canvas.bind("<Configure>", self._sync_bg_canvas)

        if self._bear_btn_icon:
            self.floating_bear = tk.Label(self.editor_container, image=self._bear_btn_icon, bg=s["bg_panel"], bd=1, relief=tk.SOLID, cursor="hand2")
        else:
            self.floating_bear = tk.Label(self.editor_container, text="\U0001f9f8", bg=s["bg_panel"], fg=s["accent"], font=("Segoe UI Emoji", 14), bd=1, relief=tk.SOLID, cursor="hand2")
        self.floating_bear.bind("<ButtonPress-1>", self._on_bear_press_capture)
        for seq in ("<ButtonRelease-1>", "<B1-Motion>"):
            self.floating_bear.bind(seq, self._focus_editor_only)
        self.floating_bear.bind("<Double-Button-1>", lambda e: (self._open_search_bar_internal(), "break")[1])
        self.floating_bear.bind("<Enter>", self._show_bear_card, add="+")
        self.floating_bear.bind("<Leave>", self._hide_bear_card, add="+")
        self.floating_bear.bind("<Button-3>", lambda e: self.return_to_last_click(), add="+")
        self._md_viewer_win = None


        if self.bear_toggle_on:
            self.floating_bear.place(relx=1.0, x=-34, y=10, anchor="ne")
            self.floating_bear.lift()

        self.v_scroll.command = self._on_scrollbar_y
        self.h_scroll.command = self.text.xview

        for widget in (self.title_bar, self.title_lbl):
            widget.bind("<ButtonPress-1>", self._start_window_drag)
            widget.bind("<B1-Motion>", self._on_window_drag)
            widget.bind("<ButtonRelease-1>", self._stop_window_drag)
