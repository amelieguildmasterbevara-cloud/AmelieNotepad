import os
import sys
import glob
import socket
import threading
import datetime
import tkinter as tk
from tkinter import filedialog, messagebox


APP_PORT = 47891


def get_app_dir():
    if getattr(sys, "frozen", False):
        return os.path.dirname(os.path.abspath(sys.executable))
    return os.path.dirname(os.path.abspath(__file__))


def get_resource_dir():
    if getattr(sys, "frozen", False) and hasattr(sys, "_MEIPASS"):
        return sys._MEIPASS
    return os.path.dirname(os.path.abspath(__file__))


def forward_to_existing_instance(filepath):
    try:
        with socket.create_connection(("127.0.0.1", APP_PORT), timeout=0.35) as sock:
            payload = filepath if filepath else "__FOCUS__"
            sock.sendall(payload.encode("utf-8"))
        return True
    except Exception:
        return False


class AmelieNotepad:
    def __init__(self, root, initial_file=None):
        self.root = root
        self.app_dir = get_app_dir()
        self.res_dir = get_resource_dir()
        self.backup_dir = os.path.join(self.app_dir, "Backups")
        os.makedirs(self.backup_dir, exist_ok=True)

        self.current_file = None
        self.saved_lines = []
        self.marked_lines = set()
        self.protected_range = None
        self.is_dragging = False
        self.drag_anchor = None
        self.drag_last_x = 0
        self.drag_last_y = 0
        self.drag_scroll_job = None
        self.search_matches = []
        self.current_match_idx = -1

        self.bg_main = "#0b1118"
        self.bg_panel = "#0f1722"
        self.bg_input = "#142030"
        self.border_cyan = "#2ad4eb"
        self.accent_cyan = "#38e8ff"
        self.text_fg = "#e2eef8"
        self.muted_fg = "#5c768a"
        self.highlight_bg = "#38e8ff"
        self.highlight_fg = "#06101a"
        self.marker_row_bg = "#102838"

        self.editor_font = ("Consolas", 11)
        self.ui_font = ("Segoe UI", 9)
        self.ui_font_bold = ("Segoe UI", 9, "bold")

        self.root.title("AmelieNotepad")
        self.root.geometry("980x660")
        self.root.minsize(640, 400)
        self.root.configure(bg=self.bg_main)

        self._apply_window_icons()
        self._build_ui()
        self._bind_events()
        self._start_ipc_server()

        if initial_file and os.path.isfile(initial_file):
            self.load_file(initial_file, skip_switch_save=True)
        else:
            self._set_saved_snapshot()
            self._update_title()
            self._redraw_gutter()
            self._update_cursor_status()

    def _apply_window_icons(self):
        ico_path = os.path.join(self.res_dir, "AmelieNotepad.ico")
        if not os.path.isfile(ico_path):
            ico_path = os.path.join(self.app_dir, "AmelieNotepad.ico")
        png_path = os.path.join(self.res_dir, "AmelieNotepad.png")
        if not os.path.isfile(png_path):
            png_path = os.path.join(self.app_dir, "AmelieNotepad.png")

        if os.path.isfile(ico_path):
            try:
                self.root.iconbitmap(ico_path)
            except Exception:
                pass
            try:
                import ctypes
                hwnd = ctypes.windll.user32.GetParent(self.root.winfo_id())
                if not hwnd:
                    hwnd = self.root.winfo_id()
                IMAGE_ICON = 1
                LR_LOADFROMFILE = 0x00000010
                WM_SETICON = 0x0080
                ICON_SMALL = 0
                ICON_BIG = 1
                hicon_big = ctypes.windll.user32.LoadImageW(0, ico_path, IMAGE_ICON, 48, 48, LR_LOADFROMFILE)
                hicon_small = ctypes.windll.user32.LoadImageW(0, ico_path, IMAGE_ICON, 16, 16, LR_LOADFROMFILE)
                if hicon_big:
                    ctypes.windll.user32.SendMessageW(hwnd, WM_SETICON, ICON_BIG, hicon_big)
                if hicon_small:
                    ctypes.windll.user32.SendMessageW(hwnd, WM_SETICON, ICON_SMALL, hicon_small)
            except Exception:
                pass

        self._status_icon = None
        if os.path.isfile(png_path):
            try:
                full_img = tk.PhotoImage(file=png_path)
                self.root.iconphoto(True, full_img)
                self._full_icon_img = full_img
                factor = max(1, full_img.width() // 16)
                self._status_icon = full_img.subsample(factor, factor)
            except Exception:
                pass

    def _build_ui(self):
        self.top_bar = tk.Frame(self.root, bg=self.bg_panel, height=34)
        self.top_bar.pack(side=tk.TOP, fill=tk.X)
        self.top_bar.pack_propagate(False)

        tk.Frame(self.root, bg=self.border_cyan, height=1).pack(side=tk.TOP, fill=tk.X)

        btn_style = {
            "bg": self.bg_panel,
            "fg": self.text_fg,
            "activebackground": self.bg_input,
            "activeforeground": self.accent_cyan,
            "bd": 0,
            "padx": 10,
            "pady": 4,
            "font": self.ui_font,
            "cursor": "hand2",
        }

        tk.Button(self.top_bar, text="Open", command=self.open_file_dialog, **btn_style).pack(side=tk.LEFT, padx=(6, 2))
        tk.Button(self.top_bar, text="Save (Ctrl+S)", command=self.save_file, **btn_style).pack(side=tk.LEFT, padx=2)
        tk.Button(self.top_bar, text="Search (Ctrl+F)", command=self.toggle_search, **btn_style).pack(side=tk.LEFT, padx=2)
        tk.Button(self.top_bar, text="Go To (Ctrl+G)", command=self.toggle_goto, **btn_style).pack(side=tk.LEFT, padx=2)

        self.top_hint = tk.Label(
            self.top_bar,
            text="Ready | Ctrl+Q: Word | Ctrl+E: Function | Auto-saves on exit",
            bg=self.bg_panel,
            fg=self.muted_fg,
            font=self.ui_font,
        )
        self.top_hint.pack(side=tk.RIGHT, padx=10)

        self.search_bar = tk.Frame(self.root, bg=self.bg_panel)
        self.search_border = tk.Frame(self.root, bg=self.border_cyan, height=1)

        tk.Label(self.search_bar, text="Find:", bg=self.bg_panel, fg=self.accent_cyan, font=self.ui_font_bold).pack(
            side=tk.LEFT, padx=(10, 4), pady=4
        )
        self.search_var = tk.StringVar()
        self.search_entry = tk.Entry(
            self.search_bar,
            textvariable=self.search_var,
            bg=self.bg_input,
            fg=self.text_fg,
            insertbackground=self.accent_cyan,
            relief=tk.FLAT,
            font=self.ui_font,
            width=26,
        )
        self.search_entry.pack(side=tk.LEFT, padx=4, pady=4, ipady=2)

        tk.Button(self.search_bar, text="Prev", command=self.prev_match, **btn_style).pack(side=tk.LEFT, padx=1)
        tk.Button(self.search_bar, text="Next", command=self.next_match, **btn_style).pack(side=tk.LEFT, padx=1)

        self.search_count_lbl = tk.Label(
            self.search_bar, text="0 matches", bg=self.bg_panel, fg=self.muted_fg, font=self.ui_font
        )
        self.search_count_lbl.pack(side=tk.LEFT, padx=6)

        self.search_pills_frame = tk.Frame(self.search_bar, bg=self.bg_panel)
        self.search_pills_frame.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=4)

        tk.Button(self.search_bar, text="✕", command=self.hide_search, **btn_style).pack(side=tk.RIGHT, padx=6)

        self.goto_bar = tk.Frame(self.root, bg=self.bg_panel)
        self.goto_border = tk.Frame(self.root, bg=self.border_cyan, height=1)

        tk.Label(self.goto_bar, text="Go to line:", bg=self.bg_panel, fg=self.accent_cyan, font=self.ui_font_bold).pack(
            side=tk.LEFT, padx=(10, 4), pady=4
        )
        self.goto_var = tk.StringVar()
        self.goto_entry = tk.Entry(
            self.goto_bar,
            textvariable=self.goto_var,
            bg=self.bg_input,
            fg=self.text_fg,
            insertbackground=self.accent_cyan,
            relief=tk.FLAT,
            font=self.ui_font,
            width=12,
        )
        self.goto_entry.pack(side=tk.LEFT, padx=4, pady=4, ipady=2)
        tk.Button(self.goto_bar, text="Jump", command=self.execute_goto, **btn_style).pack(side=tk.LEFT, padx=2)
        tk.Button(self.goto_bar, text="✕", command=self.hide_goto, **btn_style).pack(side=tk.RIGHT, padx=6)

        tk.Frame(self.root, bg=self.border_cyan, height=1).pack(side=tk.BOTTOM, fill=tk.X)
        self.status_bar = tk.Frame(self.root, bg=self.bg_panel, height=24)
        self.status_bar.pack(side=tk.BOTTOM, fill=tk.X)
        self.status_bar.pack_propagate(False)

        if self._status_icon:
            tk.Label(self.status_bar, image=self._status_icon, bg=self.bg_panel).pack(side=tk.LEFT, padx=(8, 4))

        self.status_left = tk.Label(
            self.status_bar,
            text="AmelieNotepad v17",
            bg=self.bg_panel,
            fg=self.accent_cyan,
            font=self.ui_font_bold,
        )
        self.status_left.pack(side=tk.LEFT, padx=(2, 8))

        self.status_mid = tk.Label(
            self.status_bar,
            text="Ctrl+Q: Word | Ctrl+E: Function | F2: Mark | F3: Next Mark | Esc: Clear",
            bg=self.bg_panel,
            fg=self.muted_fg,
            font=self.ui_font,
        )
        self.status_mid.pack(side=tk.LEFT, padx=6)

        self.status_right = tk.Label(
            self.status_bar,
            text="Ln 1, Col 1 | UTF-8",
            bg=self.bg_panel,
            fg=self.text_fg,
            font=self.ui_font,
        )
        self.status_right.pack(side=tk.RIGHT, padx=10)

        self.editor_container = tk.Frame(self.root, bg=self.bg_main)
        self.editor_container.pack(side=tk.TOP, fill=tk.BOTH, expand=True)

        self.gutter = tk.Canvas(
            self.editor_container,
            width=54,
            bg=self.bg_panel,
            highlightthickness=0,
            bd=0,
        )
        self.gutter.pack(side=tk.LEFT, fill=tk.Y)

        tk.Frame(self.editor_container, bg="#172638", width=1).pack(side=tk.LEFT, fill=tk.Y)

        self.v_scroll = tk.Scrollbar(self.editor_container, orient=tk.VERTICAL)
        self.v_scroll.pack(side=tk.RIGHT, fill=tk.Y)

        self.h_scroll = tk.Scrollbar(self.editor_container, orient=tk.HORIZONTAL)
        self.h_scroll.pack(side=tk.BOTTOM, fill=tk.X)

        self.text = tk.Text(
            self.editor_container,
            bg=self.bg_main,
            fg=self.text_fg,
            exportselection=False,
            insertbackground=self.accent_cyan,
            selectbackground=self.highlight_bg,
            selectforeground=self.highlight_fg,
            font=self.editor_font,
            undo=True,
            maxundo=-1,
            wrap=tk.NONE,
            bd=0,
            padx=8,
            pady=6,
            yscrollcommand=self._on_text_yscroll,
            xscrollcommand=self.h_scroll.set,
        )
        self.text.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

        self.v_scroll.config(command=self._on_scrollbar_y)
        self.h_scroll.config(command=self.text.xview)

        self.text.tag_configure("protected_hl", background=self.highlight_bg, foreground=self.highlight_fg)
        self.text.tag_configure("marked_line", background=self.marker_row_bg)
        self.text.tag_configure("search_hit", background="#1d4ed8", foreground="#ffffff")
        self.text.tag_configure("search_active", background="#f59e0b", foreground="#06101a")

    def _bind_events(self):
        self.root.bind("<Control-s>", lambda e: (self.save_file(), "break")[1])
        self.root.bind("<Control-o>", lambda e: (self.open_file_dialog(), "break")[1])
        self.root.bind("<Control-f>", lambda e: (self.toggle_search(), "break")[1])
        self.root.bind("<Control-g>", lambda e: (self.toggle_goto(), "break")[1])
        self.root.bind("<Control-a>", self._select_all_protected)
        self.root.bind("<Alt-a>", self._select_all_protected)
        self.root.bind("<Control-c>", self._copy_protected_or_sel)
        self.root.bind("<Escape>", self._on_escape)
        self.root.bind("<F2>", lambda e: (self.toggle_current_line_marker(), "break")[1])
        self.root.bind("<F3>", lambda e: (self.jump_next_marker(), "break")[1])
        self.root.bind("<FocusOut>", self._on_focus_out)

        self.text.unbind_class("Text", "<Control-e>")
        self.text.unbind_class("Text", "<Control-q>")
        self.text.unbind_class("Text", "<Double-Button-1>")
        self.text.unbind_class("Text", "<Triple-Button-1>")
        self.text.unbind_class("Text", "<B1-Motion>")
        self.text.unbind_class("Text", "<B1-Leave>")
        self.text.unbind_class("Text", "<B1-Enter>")

        self.text.bind("<Control-q>", self._select_word_protected)
        self.text.bind("<Control-Q>", self._select_word_protected)
        self.text.bind("<Control-e>", self._select_function_protected)
        self.text.bind("<Control-E>", self._select_function_protected)
        self.text.bind("<Shift-End>", self._select_to_line_end_protected)
        self.text.bind("<Shift-Home>", self._select_to_line_start_protected)

        self.text.bind("<Control-v>", self._paste_replace_protected)
        self.text.bind("<ButtonPress-1>", self._on_text_mouse_down)
        self.text.bind("<Double-Button-1>", lambda e: "break")
        self.text.bind("<Triple-Button-1>", lambda e: "break")
        self.text.bind("<B1-Motion>", self._on_text_mouse_drag)
        self.text.bind("<ButtonRelease-1>", self._on_text_mouse_up)
        self.text.bind("<KeyPress>", self._on_text_key_press)
        self.text.bind("<KeyRelease>", self._on_text_key_release)
        self.text.bind("<Configure>", lambda e: self._redraw_gutter())
        self.text.bind("<MouseWheel>", lambda e: self.root.after_idle(self._redraw_gutter))

        self.gutter.bind("<Button-1>", self._on_gutter_click)

        self.search_var.trace_add("write", lambda *_: self.update_search_matches())
        self.search_entry.bind("<Return>", lambda e: (self.next_match(), "break")[1])
        self.search_entry.bind("<Shift-Return>", lambda e: (self.prev_match(), "break")[1])
        self.goto_entry.bind("<Return>", lambda e: (self.execute_goto(), "break")[1])

        self.root.protocol("WM_DELETE_WINDOW", self._on_close)

    def _on_focus_out(self, event):
        self.root.after(40, self._check_focus_lost)

    def _check_focus_lost(self):
        try:
            if self.root.focus_displayof() is None:
                self.hide_search()
                self.hide_goto()
        except Exception:
            self.hide_search()
            self.hide_goto()

    def _on_escape(self, event=None):
        had_bar = self.search_bar.winfo_ismapped() or self.goto_bar.winfo_ismapped()
        if had_bar:
            self.hide_search()
            self.hide_goto()
            return "break"
        if self.protected_range:
            self._clear_protected_highlight()
            return "break"

    def _clear_protected_highlight(self):
        self.protected_range = None
        self.text.tag_remove("protected_hl", "1.0", tk.END)
        self.text.tag_remove("sel", "1.0", tk.END)
        self._update_cursor_status()

    def _apply_protected_range(self, start_idx, end_idx):
        if self.text.compare(start_idx, "==", end_idx):
            return
        if self.text.compare(start_idx, ">", end_idx):
            start_idx, end_idx = end_idx, start_idx
        self.protected_range = (start_idx, end_idx)
        self.text.tag_remove("protected_hl", "1.0", tk.END)
        self.text.tag_add("protected_hl", start_idx, end_idx)
        self.text.tag_raise("protected_hl")
        self.text.tag_remove("sel", "1.0", tk.END)
        self._update_cursor_status()

    def _select_all_protected(self, event=None):
        if event and event.widget in (self.search_entry, self.goto_entry):
            return
        self._clear_protected_highlight()
        end_idx = self.text.index("end-1c")
        if end_idx != "1.0":
            self._apply_protected_range("1.0", end_idx)
        return "break"

    def _select_word_protected(self, event=None):
        if event and event.widget in (self.search_entry, self.goto_entry):
            return
        ins = self.text.index("insert")
        line_num, col = map(int, ins.split("."))
        line_text = self.text.get(f"{line_num}.0", f"{line_num}.end")
        if not line_text:
            return "break"

        def is_word_char(ch):
            return ch.isalnum() or ch == "_"

        if col >= len(line_text) and col > 0 and is_word_char(line_text[col - 1]):
            col -= 1
        elif col < len(line_text) and not is_word_char(line_text[col]) and col > 0 and is_word_char(line_text[col - 1]):
            col -= 1

        if col >= len(line_text) or not is_word_char(line_text[col]):
            return "break"

        start_col = col
        while start_col > 0 and is_word_char(line_text[start_col - 1]):
            start_col -= 1

        end_col = col + 1
        while end_col < len(line_text) and is_word_char(line_text[end_col]):
            end_col += 1

        self._apply_protected_range(f"{line_num}.{start_col}", f"{line_num}.{end_col}")
        return "break"

    def _select_function_protected(self, event=None):
        if event and event.widget in (self.search_entry, self.goto_entry):
            return
        ins = self.text.index("insert")
        line_num, col = map(int, ins.split("."))
        line_text = self.text.get(f"{line_num}.0", f"{line_num}.end")
        if not line_text:
            return "break"

        def is_ident_char(ch):
            return ch.isalnum() or ch in ("_", ".", ":")

        search_pos = min(col, len(line_text) - 1) if line_text else 0
        open_paren_col = -1

        depth = 0
        for i in range(search_pos, -1, -1):
            ch = line_text[i]
            if ch == ")" and i < search_pos:
                depth += 1
            elif ch == "(":
                if depth == 0:
                    open_paren_col = i
                    break
                depth -= 1

        if open_paren_col == -1:
            end_word = search_pos
            while end_word < len(line_text) and is_ident_char(line_text[end_word]):
                end_word += 1
            while end_word < len(line_text) and line_text[end_word] == " ":
                end_word += 1
            if end_word < len(line_text) and line_text[end_word] == "(":
                open_paren_col = end_word

        if open_paren_col == -1:
            return self._select_word_protected(event)

        name_end = open_paren_col
        while name_end > 0 and line_text[name_end - 1] == " ":
            name_end -= 1
        name_start = name_end
        while name_start > 0 and is_ident_char(line_text[name_start - 1]):
            name_start -= 1

        if name_start == name_end:
            name_start = open_paren_col

        close_paren_col = -1
        depth = 0
        for j in range(open_paren_col, len(line_text)):
            if line_text[j] == "(":
                depth += 1
            elif line_text[j] == ")":
                depth -= 1
                if depth == 0:
                    close_paren_col = j + 1
                    break

        if close_paren_col == -1:
            close_paren_col = len(line_text)

        self._apply_protected_range(f"{line_num}.{name_start}", f"{line_num}.{close_paren_col}")
        return "break"

    def _select_to_line_end_protected(self, event=None):
        ins = self.text.index("insert")
        line_num = ins.split(".")[0]
        end_idx = f"{line_num}.end"
        if ins != end_idx:
            self._apply_protected_range(ins, end_idx)
        return "break"

    def _select_to_line_start_protected(self, event=None):
        ins = self.text.index("insert")
        line_num = ins.split(".")[0]
        start_idx = f"{line_num}.0"
        if ins != start_idx:
            self._apply_protected_range(start_idx, ins)
        return "break"

    def _is_click_inside_protected_geometry(self, event):
        if not self.protected_range:
            return False
        start, end = self.protected_range
        last_line_info = self.text.dlineinfo("end-1c")
        if last_line_info and event.y > (last_line_info[1] + last_line_info[3]):
            return False

        clicked_idx = self.text.index(f"@{event.x},{event.y}")
        if not (self.text.compare(start, "<=", clicked_idx) and self.text.compare(clicked_idx, "<", end)):
            return False

        end_line = int(end.split(".")[0])
        clicked_line = int(clicked_idx.split(".")[0])
        if clicked_line == end_line:
            last_char_idx = self.text.index(f"{end} - 1c")
            last_bbox = self.text.bbox(last_char_idx)
            if last_bbox is None:
                return False
            if event.x > (last_bbox[0] + last_bbox[2]):
                return False
        return True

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
        self.text.mark_set("insert", cur_idx)
        self.text.tag_remove("sel", "1.0", tk.END)
        self.text.tag_remove("protected_hl", "1.0", tk.END)
        if self.text.compare(self.drag_anchor, "<", cur_idx):
            self.text.tag_add("sel", self.drag_anchor, cur_idx)
        elif self.text.compare(cur_idx, "<", self.drag_anchor):
            self.text.tag_add("sel", cur_idx, self.drag_anchor)

    def _drag_scroll_tick(self):
        self.drag_scroll_job = None
        if not self.is_dragging or not self.drag_anchor:
            return

        w = self.text.winfo_width()
        h = self.text.winfo_height()
        x = self.drag_last_x
        y = self.drag_last_y
        scrolled = False

        # Ultra-fast progressive horizontal acceleration when dragging past edges
        if x > w - 10:
            over = max(1, x - (w - 10))
            cols = min(28, 3 + (over // 3) * 2)
            self.text.xview_scroll(cols, "units")
            scrolled = True
        elif x < 10:
            over = max(1, 10 - x)
            cols = min(28, 3 + (over // 3) * 2)
            self.text.xview_scroll(-cols, "units")
            scrolled = True

        # Fast progressive vertical acceleration when dragging past top/bottom edges
        if y > h - 10:
            over = max(1, y - (h - 10))
            rows = min(10, 1 + (over // 12))
            self.text.yview_scroll(rows, "units")
            scrolled = True
        elif y < 10:
            over = max(1, 10 - y)
            rows = min(10, 1 + (over // 12))
            self.text.yview_scroll(-rows, "units")
            scrolled = True

        if scrolled:
            clamped_x = max(0, min(w - 1, x))
            clamped_y = max(0, min(h - 1, y))
            self._update_drag_selection(clamped_x, clamped_y)
            self._redraw_gutter()

        self.drag_scroll_job = self.root.after(16, self._drag_scroll_tick)

    def _on_text_mouse_down(self, event):
        self.text.focus_set()
        if self._is_click_inside_protected_geometry(event):
            return "break"
        self._clear_protected_highlight()
        self.is_dragging = True
        self.drag_anchor = self.text.index(f"@{event.x},{event.y}")
        self.drag_last_x = event.x
        self.drag_last_y = event.y
        self.text.mark_set("insert", self.drag_anchor)
        self._update_cursor_status()
        return "break"

    def _on_text_mouse_drag(self, event):
        if not self.is_dragging or not self.drag_anchor:
            return "break"
        self.drag_last_x = event.x
        self.drag_last_y = event.y

        w = self.text.winfo_width()
        h = self.text.winfo_height()
        clamped_x = max(0, min(w - 1, event.x))
        clamped_y = max(0, min(h - 1, event.y))
        self._update_drag_selection(clamped_x, clamped_y)

        if event.x > w - 10 or event.x < 10 or event.y > h - 10 or event.y < 10:
            if self.drag_scroll_job is None:
                self.drag_scroll_job = self.root.after(16, self._drag_scroll_tick)
        else:
            self._stop_drag_scroll()
        return "break"

    def _on_text_mouse_up(self, event):
        self._stop_drag_scroll()
        if not self.is_dragging:
            return "break"
        self.is_dragging = False
        self.drag_anchor = None
        try:
            sel_start = self.text.index("sel.first")
            sel_end = self.text.index("sel.last")
            if sel_start != sel_end:
                self._apply_protected_range(sel_start, sel_end)
        except tk.TclError:
            pass
        self._update_cursor_status()
        return "break"

    def _copy_protected_or_sel(self, event=None):
        if self.protected_range:
            start, end = self.protected_range
            txt = self.text.get(start, end)
            self.root.clipboard_clear()
            self.root.clipboard_append(txt)
            return "break"

    def _paste_replace_protected(self, event=None):
        if self.protected_range:
            start, end = self.protected_range
            try:
                clip = self.root.clipboard_get()
            except tk.TclError:
                return "break"
            self.text.delete(start, end)
            self.text.insert(start, clip)
            self._clear_protected_highlight()
            self._on_content_changed()
            return "break"

    def _on_text_key_press(self, event):
        if event.state & 0x4 or event.state & 0x20000:
            return
        if self.protected_range:
            if event.keysym in ("Shift_L", "Shift_R", "Control_L", "Control_R", "Alt_L", "Alt_R", "Caps_Lock", "Escape"):
                return
            if event.keysym in ("Up", "Down", "Left", "Right", "Home", "End", "Prior", "Next"):
                self._clear_protected_highlight()
                return
            start, end = self.protected_range
            self.text.delete(start, end)
            self._clear_protected_highlight()
            if event.keysym in ("BackSpace", "Delete"):
                self._on_content_changed()
                return "break"
            if event.keysym == "Return":
                self.text.insert(start, "
")
                self._on_content_changed()
                return "break"
            if event.keysym == "Tab":
                self.text.insert(start, "    ")
                self._on_content_changed()
                return "break"
            if event.char and event.char.isprintable():
                self.text.insert(start, event.char)
                self._on_content_changed()
                return "break"

    def _on_text_key_release(self, event=None):
        self._on_content_changed()
        self._update_cursor_status()

    def _update_cursor_status(self):
        try:
            ins = self.text.index("insert")
            ln, col = ins.split(".")
            sel_info = ""
            if self.protected_range:
                s, e = self.protected_range
                sel_len = len(self.text.get(s, e))
                sel_info = f" | Selected: {sel_len} chars"
            self.status_right.config(text=f"Ln {ln}, Col {int(col)+1}{sel_info} | UTF-8")
        except Exception:
            pass

    def _on_text_yscroll(self, first, last):
        self.v_scroll.set(first, last)
        self._redraw_gutter()

    def _on_scrollbar_y(self, *args):
        self.text.yview(*args)
        self._redraw_gutter()

    def _redraw_gutter(self):
        self.gutter.delete("all")
        total_lines = int(self.text.index("end-1c").split(".")[0])
        current_lines = self.text.get("1.0", "end-1c").split("
")

        first_visible = int(self.text.index("@0,0").split(".")[0])
        last_visible = int(self.text.index(f"@0,{self.text.winfo_height()}").split(".")[0])

        for line_num in range(first_visible, min(last_visible + 1, total_lines + 1)):
            dline = self.text.dlineinfo(f"{line_num}.0")
            if dline is None:
                continue
            y = dline[1]
            h = dline[3]

            idx = line_num - 1
            is_edited = idx >= len(self.saved_lines) or current_lines[idx] != self.saved_lines[idx]
            if is_edited:
                self.gutter.create_rectangle(0, y + 1, 3, y + h - 1, fill=self.accent_cyan, outline="")

            is_marked = line_num in self.marked_lines
            if is_marked:
                self.gutter.create_oval(7, y + h // 2 - 3, 13, y + h // 2 + 3, fill=self.accent_cyan, outline="")

            fg_color = self.accent_cyan if is_marked else self.muted_fg
            self.gutter.create_text(46, y + h // 2, text=str(line_num), anchor="e", fill=fg_color, font=self.editor_font)

        self._refresh_marker_tags()

    def _on_gutter_click(self, event):
        clicked_line = int(self.text.index(f"@0,{event.y}").split(".")[0])
        if clicked_line in self.marked_lines:
            self.marked_lines.remove(clicked_line)
        else:
            self.marked_lines.add(clicked_line)
        self._redraw_gutter()

    def toggle_current_line_marker(self):
        cur_line = int(self.text.index("insert").split(".")[0])
        if cur_line in self.marked_lines:
            self.marked_lines.remove(cur_line)
        else:
            self.marked_lines.add(cur_line)
        self._redraw_gutter()

    def jump_next_marker(self):
        if not self.marked_lines:
            return
        cur_line = int(self.text.index("insert").split(".")[0])
        sorted_marks = sorted(self.marked_lines)
        next_marks = [m for m in sorted_marks if m > cur_line]
        target = next_marks[0] if next_marks else sorted_marks[0]
        self.jump_to_line(target)

    def _refresh_marker_tags(self):
        self.text.tag_remove("marked_line", "1.0", tk.END)
        total_lines = int(self.text.index("end-1c").split(".")[0])
        valid_marks = set()
        for ln in self.marked_lines:
            if 1 <= ln <= total_lines:
                valid_marks.add(ln)
                self.text.tag_add("marked_line", f"{ln}.0", f"{ln}.end+1c")
        self.marked_lines = valid_marks
        self.text.tag_lower("marked_line")

    def toggle_search(self):
        if self.search_bar.winfo_ismapped():
            self.hide_search()
        else:
            self.hide_goto()
            self.search_bar.pack(side=tk.TOP, fill=tk.X, after=self.top_bar)
            self.search_border.pack(side=tk.TOP, fill=tk.X, after=self.search_bar)
            self.search_entry.focus_set()
            self.search_entry.select_range(0, tk.END)
            self.update_search_matches()

    def hide_search(self):
        if self.search_bar.winfo_ismapped():
            self.search_bar.pack_forget()
            self.search_border.pack_forget()
            self.text.tag_remove("search_hit", "1.0", tk.END)
            self.text.tag_remove("search_active", "1.0", tk.END)
            self.text.focus_set()

    def update_search_matches(self):
        self.text.tag_remove("search_hit", "1.0", tk.END)
        self.text.tag_remove("search_active", "1.0", tk.END)
        for widget in self.search_pills_frame.winfo_children():
            widget.destroy()

        self.search_matches = []
        self.current_match_idx = -1
        query = self.search_var.get()
        if not query:
            self.search_count_lbl.config(text="0 matches")
            return

        start_pos = "1.0"
        seen_rows = []
        while True:
            pos = self.text.search(query, start_pos, stopindex=tk.END, nocase=True)
            if not pos:
                break
            end_pos = f"{pos}+{len(query)}c"
            self.text.tag_add("search_hit", pos, end_pos)
            self.search_matches.append((pos, end_pos))
            row_num = int(pos.split(".")[0])
            if row_num not in seen_rows:
                seen_rows.append(row_num)
            start_pos = end_pos

        count = len(self.search_matches)
        self.search_count_lbl.config(text=f"{count} match" if count == 1 else f"{count} matches")

        for r in seen_rows[:14]:
            pill = tk.Button(
                self.search_pills_frame,
                text=f"L{r}",
                bg=self.bg_input,
                fg=self.accent_cyan,
                activebackground=self.accent_cyan,
                activeforeground="#06101a",
                bd=0,
                padx=5,
                pady=1,
                font=("Segoe UI", 8, "bold"),
                cursor="hand2",
                command=lambda line=r: self.jump_to_line(line),
            )
            pill.pack(side=tk.LEFT, padx=2)

        if self.search_matches:
            self.current_match_idx = 0
            self._highlight_active_match()

    def _highlight_active_match(self):
        self.text.tag_remove("search_active", "1.0", tk.END)
        if 0 <= self.current_match_idx < len(self.search_matches):
            pos, end_pos = self.search_matches[self.current_match_idx]
            self.text.tag_add("search_active", pos, end_pos)
            self.text.tag_raise("search_active")
            self.text.see(pos)
            self._redraw_gutter()

    def next_match(self):
        if not self.search_matches:
            return
        self.current_match_idx = (self.current_match_idx + 1) % len(self.search_matches)
        self._highlight_active_match()

    def prev_match(self):
        if not self.search_matches:
            return
        self.current_match_idx = (self.current_match_idx - 1) % len(self.search_matches)
        self._highlight_active_match()

    def toggle_goto(self):
        if self.goto_bar.winfo_ismapped():
            self.hide_goto()
        else:
            self.hide_search()
            self.goto_bar.pack(side=tk.TOP, fill=tk.X, after=self.top_bar)
            self.goto_border.pack(side=tk.TOP, fill=tk.X, after=self.goto_bar)
            self.goto_entry.focus_set()
            self.goto_entry.select_range(0, tk.END)

    def hide_goto(self):
        if self.goto_bar.winfo_ismapped():
            self.goto_bar.pack_forget()
            self.goto_border.pack_forget()
            self.text.focus_set()

    def execute_goto(self):
        raw = self.goto_var.get().strip()
        if raw.isdigit():
            self.jump_to_line(int(raw))
            self.hide_goto()

    def jump_to_line(self, line_num):
        total_lines = int(self.text.index("end-1c").split(".")[0])
        target = max(1, min(line_num, total_lines))
        idx = f"{target}.0"
        self.text.mark_set("insert", idx)
        self.text.see(idx)
        self._redraw_gutter()
        self._update_cursor_status()

    def _set_saved_snapshot(self):
        self.saved_lines = self.text.get("1.0", "end-1c").split("
")

    def _has_unsaved_changes(self):
        current_lines = self.text.get("1.0", "end-1c").split("
")
        return current_lines != self.saved_lines

    def _on_content_changed(self):
        self._update_title()
        self._redraw_gutter()

    def _update_title(self):
        name = os.path.basename(self.current_file) if self.current_file else "Untitled"
        dirty = "*" if self._has_unsaved_changes() else ""
        self.root.title(f"{dirty}{name} - AmelieNotepad")
        self.status_left.config(text=f"AmelieNotepad v17  •  {dirty}{name}")

    def _create_backup(self, tag="auto"):
        if not self.current_file or not os.path.isfile(self.current_file):
            return
        try:
            base = os.path.basename(self.current_file)
            stamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
            bak_name = f"{base}.{stamp}_{tag}.bak"
            bak_path = os.path.join(self.backup_dir, bak_name)
            with open(self.current_file, "r", encoding="utf-8", errors="replace") as src:
                data = src.read()
            with open(bak_path, "w", encoding="utf-8") as dst:
                dst.write(data)
            all_baks = sorted(glob.glob(os.path.join(self.backup_dir, "*.bak")), key=os.path.getmtime)
            for old_bak in all_baks[:-40]:
                try:
                    os.remove(old_bak)
                except Exception:
                    pass
        except Exception:
            pass

    def open_file_dialog(self):
        path = filedialog.askopenfilename(
            title="Open File",
            filetypes=[("Lua & Text Files", "*.lua *.toc *.txt *.xml"), ("All Files", "*.*")],
        )
        if path:
            self.load_file(path)

    def load_file(self, filepath, skip_switch_save=False):
        if not skip_switch_save and self.current_file and self._has_unsaved_changes():
            self._create_backup("preswitch")
            self.save_file(silent=True)

        try:
            with open(filepath, "r", encoding="utf-8", errors="replace") as f:
                content = f.read()
        except Exception as exc:
            messagebox.showerror("Open Error", f"Could not open file:
{exc}")
            return

        self.current_file = os.path.abspath(filepath)
        self._create_backup("onopen")

        self.marked_lines.clear()
        self._clear_protected_highlight()
        self.hide_search()
        self.hide_goto()

        self.text.delete("1.0", tk.END)
        self.text.insert("1.0", content)
        self.text.edit_reset()
        self._set_saved_snapshot()
        self._update_title()
        self.text.mark_set("insert", "1.0")
        self.text.see("1.0")
        self._redraw_gutter()
        self._update_cursor_status()

    def save_file(self, silent=False):
        if not self.current_file:
            path = filedialog.asksaveasfilename(
                title="Save File",
                defaultextension=".lua",
                filetypes=[("Lua Files", "*.lua"), ("Text Files", "*.txt"), ("All Files", "*.*")],
            )
            if not path:
                return
            self.current_file = os.path.abspath(path)

        self._create_backup("presave")
        try:
            content = self.text.get("1.0", "end-1c")
            with open(self.current_file, "w", encoding="utf-8") as f:
                f.write(content)
            self._set_saved_snapshot()
            self._update_title()
            self._redraw_gutter()
            if not silent:
                self.top_hint.config(text="Saved & backed up ✓", fg=self.accent_cyan)
                self.root.after(2200, lambda: self.top_hint.config(
                    text="Ready | Ctrl+Q: Word | Ctrl+E: Function | Auto-saves on exit",
                    fg=self.muted_fg
                ))
        except Exception as exc:
            if not silent:
                messagebox.showerror("Save Error", f"Could not save file:
{exc}")

    def _on_close(self):
        self._stop_drag_scroll()
        if self.current_file and self._has_unsaved_changes():
            self._create_backup("presave")
            self.save_file(silent=True)
        self.root.destroy()

    def _start_ipc_server(self):
        def server_loop():
            try:
                srv = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
                srv.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
                srv.bind(("127.0.0.1", APP_PORT))
                srv.listen(5)
                while True:
                    conn, _ = srv.accept()
                    data = conn.recv(4096).decode("utf-8", errors="ignore").strip()
                    conn.close()
                    if data:
                        self.root.after(0, lambda p=data: self._handle_ipc_message(p))
            except Exception:
                pass

        t = threading.Thread(target=server_loop, daemon=True)
        t.start()

    def _handle_ipc_message(self, payload):
        self.root.deiconify()
        self.root.lift()
        self.root.focus_force()
        if payload != "__FOCUS__" and os.path.isfile(payload):
            self.load_file(payload)


def main():
    try:
        import ctypes
        ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID("Amelie.AmelieNotepad.17")
    except Exception:
        pass

    target_file = os.path.abspath(sys.argv[1]) if len(sys.argv) > 1 and os.path.isfile(sys.argv[1]) else None
    if forward_to_existing_instance(target_file):
        return

    root = tk.Tk()
    AmelieNotepad(root, initial_file=target_file)
    root.mainloop()


if __name__ == "__main__":
    main()
