import os
import sys
import re
import socket
import threading
import shutil
from datetime import datetime
import tkinter as tk
from tkinter import filedialog, font as tkfont


class AmelieNotepad:
    IPC_PORT = 58432

    def __init__(self, root: tk.Tk, initial_file=None):
        self.root = root
        self.root.title("AmelieNotepad")
        self.root.geometry("1120x740")
        self.root.configure(bg="#0a0f16")

        if getattr(sys, "frozen", False):
            self.app_dir = os.path.dirname(os.path.abspath(sys.executable))
            self.bundle_dir = getattr(sys, "_MEIPASS", self.app_dir)
        else:
            self.app_dir = os.path.dirname(os.path.abspath(__file__))
            self.bundle_dir = self.app_dir

        self._apply_window_icon()

        # Amelie Faded-Glass & Cyan Palette
        self.bg_main = "#0b1118"
        self.bg_gutter = "#080d13"
        self.bg_bar = "#0f1722"
        self.border_cyan = "#2ad4eb"
        self.accent_cyan = "#38e8ff"
        self.text_fg = "#e6f4f8"
        self.muted_fg = "#5c768a"
        self.highlight_bg = "#38e8ff"
        self.highlight_fg = "#06101a"
        self.marker_row_bg = "#102838"
        self.edited_bar = "#38e8ff"

        self.backup_dir = os.path.join(self.app_dir, "Backups")
        os.makedirs(self.backup_dir, exist_ok=True)

        self.file_path = None
        self.saved_lines = []
        self.marked_lines = set()
        self.protected_range = None
        self.is_dragging = False
        self.search_visible = False
        self.goto_visible = False

        self._build_ui()
        self._bind_events()
        self._start_ipc_server()

        if initial_file and os.path.isfile(initial_file):
            self.open_file(initial_file, skip_switch_save=True)
        else:
            self._snapshot_saved_state()
            self._redraw_gutter()
            self._update_cursor_status()

    def _resolve_asset(self, filename: str):
        p1 = os.path.join(self.app_dir, filename)
        if os.path.isfile(p1):
            return p1
        p2 = os.path.join(self.bundle_dir, filename)
        if os.path.isfile(p2):
            return p2
        return None

    def _apply_window_icon(self):
        ico_path = self._resolve_asset("AmelieNotepad.ico")
        png_path = self._resolve_asset("AmelieNotepad.png")
        if ico_path:
            try:
                self.root.iconbitmap(ico_path)
            except Exception:
                pass
        if png_path:
            try:
                self._icon_img = tk.PhotoImage(file=png_path)
                self.root.iconphoto(True, self._icon_img)
            except Exception:
                pass
        if ico_path and sys.platform == "win32":
            try:
                import ctypes
                self.root.update_idletasks()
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

    def _start_ipc_server(self):
        def server_loop():
            srv = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            srv.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
            try:
                srv.bind(("127.0.0.1", self.IPC_PORT))
                srv.listen(5)
            except OSError:
                return
            while True:
                try:
                    conn, _ = srv.accept()
                    data = conn.recv(4096).decode("utf-8", errors="replace").strip()
                    conn.close()
                    if data:
                        self.root.after(0, lambda p=data: self._handle_incoming_file(p))
                except Exception:
                    break

        t = threading.Thread(target=server_loop, daemon=True)
        t.start()

    def _handle_incoming_file(self, path: str):
        self.root.deiconify()
        self.root.lift()
        self.root.focus_force()
        if os.path.isfile(path):
            self.open_file(path)

    def _build_ui(self):
        self.editor_font = tkfont.Font(family="Consolas", size=11)
        self.ui_font = tkfont.Font(family="Segoe UI", size=9)
        self.status_font = tkfont.Font(family="Segoe UI", size=8)

        # Top Bar
        self.top_bar = tk.Frame(self.root, bg=self.bg_bar, height=30)
        self.top_bar.pack(side=tk.TOP, fill=tk.X)
        self.top_bar.pack_propagate(False)

        self.btn_open = tk.Button(
            self.top_bar, text="Open", command=self.open_file,
            bg=self.bg_bar, fg=self.accent_cyan, activebackground="#162436",
            activeforeground="#ffffff", relief=tk.FLAT, bd=0, padx=10, font=self.ui_font, cursor="hand2"
        )
        self.btn_open.pack(side=tk.LEFT, padx=(6, 2), pady=3)

        self.btn_save = tk.Button(
            self.top_bar, text="Save (Ctrl+S)", command=self.save_file,
            bg=self.bg_bar, fg=self.accent_cyan, activebackground="#162436",
            activeforeground="#ffffff", relief=tk.FLAT, bd=0, padx=10, font=self.ui_font, cursor="hand2"
        )
        self.btn_save.pack(side=tk.LEFT, padx=2, pady=3)

        self.btn_find = tk.Button(
            self.top_bar, text="Search (Ctrl+F)", command=self.toggle_search,
            bg=self.bg_bar, fg=self.text_fg, activebackground="#162436",
            activeforeground=self.accent_cyan, relief=tk.FLAT, bd=0, padx=10, font=self.ui_font, cursor="hand2"
        )
        self.btn_find.pack(side=tk.LEFT, padx=2, pady=3)

        self.btn_goto = tk.Button(
            self.top_bar, text="Go To (Ctrl+G)", command=self.toggle_goto,
            bg=self.bg_bar, fg=self.text_fg, activebackground="#162436",
            activeforeground=self.accent_cyan, relief=tk.FLAT, bd=0, padx=10, font=self.ui_font, cursor="hand2"
        )
        self.btn_goto.pack(side=tk.LEFT, padx=2, pady=3)

        self.status_label = tk.Label(
            self.top_bar, text="Ready  |  Ctrl+Q: Word  |  Ctrl+E: Func()  |  Auto-saves on switch & exit",
            bg=self.bg_bar, fg=self.muted_fg, font=self.ui_font
        )
        self.status_label.pack(side=tk.RIGHT, padx=12)

        tk.Frame(self.root, bg=self.border_cyan, height=1).pack(side=tk.TOP, fill=tk.X)

        # Collapsible Search Bar (Ctrl+F)
        self.search_frame = tk.Frame(self.root, bg=self.bg_bar)

        search_row1 = tk.Frame(self.search_frame, bg=self.bg_bar)
        search_row1.pack(fill=tk.X, padx=8, pady=(6, 4))

        tk.Label(search_row1, text="Find:", bg=self.bg_bar, fg=self.accent_cyan, font=self.ui_font).pack(side=tk.LEFT, padx=(0, 6))

        self.search_var = tk.StringVar()
        self.search_entry = tk.Entry(
            search_row1, textvariable=self.search_var, bg="#080d13", fg=self.text_fg,
            insertbackground=self.accent_cyan, relief=tk.FLAT, font=self.editor_font, width=32,
            highlightthickness=1, highlightbackground=self.border_cyan, highlightcolor=self.accent_cyan
        )
        self.search_entry.pack(side=tk.LEFT, padx=(0, 6))

        tk.Button(
            search_row1, text="Prev", command=lambda: self.jump_search(-1),
            bg="#132030", fg=self.text_fg, relief=tk.FLAT, padx=8, font=self.ui_font, cursor="hand2"
        ).pack(side=tk.LEFT, padx=2)

        tk.Button(
            search_row1, text="Next", command=lambda: self.jump_search(1),
            bg="#132030", fg=self.text_fg, relief=tk.FLAT, padx=8, font=self.ui_font, cursor="hand2"
        ).pack(side=tk.LEFT, padx=2)

        self.search_count_lbl = tk.Label(search_row1, text="", bg=self.bg_bar, fg=self.muted_fg, font=self.ui_font)
        self.search_count_lbl.pack(side=tk.LEFT, padx=8)

        tk.Button(
            search_row1, text="X", command=self.hide_search,
            bg=self.bg_bar, fg=self.muted_fg, activeforeground=self.accent_cyan,
            relief=tk.FLAT, font=self.ui_font, cursor="hand2"
        ).pack(side=tk.RIGHT)

        self.rows_bar = tk.Frame(self.search_frame, bg=self.bg_bar)
        self.rows_bar.pack(fill=tk.X, padx=8, pady=(0, 6))

        # Collapsible Go-To Line Bar (Ctrl+G)
        self.goto_frame = tk.Frame(self.root, bg=self.bg_bar)
        goto_row = tk.Frame(self.goto_frame, bg=self.bg_bar)
        goto_row.pack(fill=tk.X, padx=8, pady=5)

        tk.Label(goto_row, text="Go to Line:", bg=self.bg_bar, fg=self.accent_cyan, font=self.ui_font).pack(side=tk.LEFT, padx=(0, 6))

        self.goto_var = tk.StringVar()
        self.goto_entry = tk.Entry(
            goto_row, textvariable=self.goto_var, bg="#080d13", fg=self.text_fg,
            insertbackground=self.accent_cyan, relief=tk.FLAT, font=self.editor_font, width=12,
            highlightthickness=1, highlightbackground=self.border_cyan, highlightcolor=self.accent_cyan
        )
        self.goto_entry.pack(side=tk.LEFT, padx=(0, 6))

        tk.Button(
            goto_row, text="Jump", command=self._submit_goto,
            bg="#132030", fg=self.accent_cyan, relief=tk.FLAT, padx=10, font=self.ui_font, cursor="hand2"
        ).pack(side=tk.LEFT, padx=2)

        tk.Button(
            goto_row, text="X", command=self.hide_goto,
            bg=self.bg_bar, fg=self.muted_fg, activeforeground=self.accent_cyan,
            relief=tk.FLAT, font=self.ui_font, cursor="hand2"
        ).pack(side=tk.RIGHT)

        # Bottom Status Bar
        self.bottom_bar = tk.Frame(self.root, bg=self.bg_bar, height=24)
        self.bottom_bar.pack(side=tk.BOTTOM, fill=tk.X)
        self.bottom_bar.pack_propagate(False)

        tk.Frame(self.root, bg=self.border_cyan, height=1).pack(side=tk.BOTTOM, fill=tk.X)

        png_path = self._resolve_asset("AmelieNotepad.png")
        if png_path:
            try:
                raw_png = tk.PhotoImage(file=png_path)
                factor = max(1, raw_png.width() // 16)
                self._bottom_icon_img = raw_png.subsample(factor, factor)
                tk.Label(
                    self.bottom_bar, image=self._bottom_icon_img,
                    bg=self.bg_bar, bd=0
                ).pack(side=tk.LEFT, padx=(8, 4), pady=2)
            except Exception:
                pass

        self.bottom_left_lbl = tk.Label(
            self.bottom_bar,
            text="AmelieNotepad v15  |  Ctrl+Q: Word  |  Ctrl+E: Func()  |  F2: Mark  |  Esc: Clear",
            bg=self.bg_bar, fg=self.muted_fg, font=self.status_font
        )
        self.bottom_left_lbl.pack(side=tk.LEFT, padx=(2, 8))

        self.bottom_right_lbl = tk.Label(
            self.bottom_bar,
            text="Ln 1, Col 1  |  UTF-8",
            bg=self.bg_bar, fg=self.accent_cyan, font=self.status_font
        )
        self.bottom_right_lbl.pack(side=tk.RIGHT, padx=10)

        # Editor Area (Gutter + Text + Vertical & Horizontal Scrollbars)
        self.editor_container = tk.Frame(self.root, bg=self.bg_main)
        self.editor_container.pack(fill=tk.BOTH, expand=True)

        self.gutter = tk.Canvas(
            self.editor_container, width=64, bg=self.bg_gutter,
            highlightthickness=0, bd=0, cursor="hand2"
        )
        self.gutter.pack(side=tk.LEFT, fill=tk.Y)

        self.scrollbar = tk.Scrollbar(self.editor_container, orient=tk.VERTICAL)
        self.scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

        self.h_scrollbar = tk.Scrollbar(self.editor_container, orient=tk.HORIZONTAL)
        self.h_scrollbar.pack(side=tk.BOTTOM, fill=tk.X)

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
            wrap=tk.NONE,
            bd=0,
            padx=8,
            pady=4,
            yscrollcommand=self._on_text_scroll,
            xscrollcommand=self.h_scrollbar.set,
            tabs=("4c",)
        )
        self.text.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        self.scrollbar.config(command=self._on_scrollbar)
        self.h_scrollbar.config(command=self.text.xview)

        self.text.tag_configure("protected_hl", background=self.highlight_bg, foreground=self.highlight_fg)
        self.text.tag_configure("marked_line", background=self.marker_row_bg)
        self.text.tag_configure("search_hit", background="#1e3a5f", foreground="#38e8ff")
        self.text.tag_lower("marked_line")

    def _bind_events(self):
        # Unbind default Text class shortcuts that conflict with custom bindings
        for seq in ("<Control-e>", "<Control-E>", "<Control-q>", "<Control-Q>"):
            try:
                self.text.unbind_class("Text", seq)
            except Exception:
                pass

        self.root.bind("<Control-s>", lambda e: (self.save_file(), "break")[1])
        self.root.bind("<Control-o>", lambda e: (self.open_file(), "break")[1])
        self.root.bind("<Control-f>", lambda e: (self.toggle_search(), "break")[1])
        self.root.bind("<Control-g>", lambda e: (self.toggle_goto(), "break")[1])
        self.root.bind("<Control-a>", self._select_all_protected)
        self.root.bind("<Alt-a>", self._select_all_protected)

        self.text.bind("<Control-q>", self._select_word_protected)
        self.text.bind("<Control-Q>", self._select_word_protected)
        self.text.bind("<Control-e>", self._select_func_call_protected)
        self.text.bind("<Control-E>", self._select_func_call_protected)

        self.root.bind("<Control-c>", self._copy_protected_or_sel)
        self.text.bind("<Control-v>", self._paste_replace_protected)
        self.text.bind("<KeyPress>", self._on_text_key_press)
        self.root.bind("<Escape>", self._on_escape_pressed)

        self.root.bind("<F2>", lambda e: self.toggle_current_line_marker())
        self.root.bind("<F3>", lambda e: self.jump_next_marker())

        self.root.bind("<FocusOut>", self._on_window_focus_out)
        self.root.protocol("WM_DELETE_WINDOW", self._on_close)

        # Mouse click-protection + disable double/triple-click auto-highlighting
        self.text.bind("<ButtonPress-1>", self._on_text_mouse_down)
        self.text.bind("<Double-Button-1>", lambda e: "break")
        self.text.bind("<Triple-Button-1>", lambda e: "break")
        self.text.bind("<B1-Motion>", self._on_text_mouse_drag)
        self.text.bind("<ButtonRelease-1>", self._on_text_mouse_up)

        self.gutter.bind("<Button-1>", self._on_gutter_click)

        self.text.bind("<KeyRelease>", lambda e: (self._on_content_changed(), self._update_cursor_status()))
        self.text.bind("<ButtonRelease-1>", lambda e: self._update_cursor_status(), add="+")
        self.text.bind("<Configure>", lambda e: self._redraw_gutter())
        self.search_var.trace_add("write", lambda *_: self._run_search())
        self.search_entry.bind("<Return>", lambda e: self.jump_search(1))
        self.goto_entry.bind("<Return>", lambda e: self._submit_goto())

    def _on_escape_pressed(self, event=None):
        if self.search_visible or self.goto_visible:
            self.hide_search()
            self.hide_goto()
            return "break"
        if self.protected_range:
            self._clear_protected_highlight()
            self._update_cursor_status()
            return "break"

    def _select_all_protected(self, event=None):
        if event and event.widget in (self.search_entry, self.goto_entry):
            return
        self._clear_protected_highlight()
        end_idx = self.text.index("end-1c")
        if end_idx != "1.0":
            self.protected_range = ("1.0", end_idx)
            self.text.tag_add("protected_hl", "1.0", end_idx)
            self.text.tag_raise("protected_hl")
            self._update_cursor_status()
        return "break"

    def _select_word_protected(self, event=None):
        if event and event.widget in (self.search_entry, self.goto_entry):
            return
        ins = self.text.index("insert")
        line_num, col_str = ins.split(".")
        col = int(col_str)
        line_text = self.text.get(f"{line_num}.0", f"{line_num}.end")
        if not line_text:
            return "break"

        def is_word_char(ch):
            return ch.isalnum() or ch == "_"

        idx = min(col, len(line_text) - 1)
        if not is_word_char(line_text[idx]) and idx > 0 and is_word_char(line_text[idx - 1]):
            idx -= 1

        if is_word_char(line_text[idx]):
            start_col = idx
            while start_col > 0 and is_word_char(line_text[start_col - 1]):
                start_col -= 1
            end_col = idx + 1
            while end_col < len(line_text) and is_word_char(line_text[end_col]):
                end_col += 1
        else:
            start_col = idx
            end_col = idx + 1

        word_start = f"{line_num}.{start_col}"
        word_end = f"{line_num}.{end_col}"
        self._clear_protected_highlight()
        self.protected_range = (word_start, word_end)
        self.text.tag_add("protected_hl", word_start, word_end)
        self.text.tag_raise("protected_hl")
        self._update_cursor_status()
        return "break"

    def _select_func_call_protected(self, event=None):
        """Selects FunctionName(args) around the cursor, ignoring prefixes like 'local function '."""
        if event and event.widget in (self.search_entry, self.goto_entry):
            return
        ins = self.text.index("insert")
        line_num, col_str = ins.split(".")
        col = int(col_str)
        line_text = self.text.get(f"{line_num}.0", f"{line_num}.end")
        if not line_text:
            return "break"

        # Match identifier (including dot/colon chains like ns.Func or frame:SetPoint) followed by (...)
        pattern = re.compile(r"[A-Za-z_][A-Za-z0-9_.:]*\s*\(")
        best_span = None

        for m in pattern.finditer(line_text):
            name_start = m.start()
            open_paren = m.end() - 1
            depth = 0
            close_paren = None
            for i in range(open_paren, len(line_text)):
                ch = line_text[i]
                if ch == "(":
                    depth += 1
                elif ch == ")":
                    depth -= 1
                    if depth == 0:
                        close_paren = i + 1
                        break
            if close_paren is None:
                close_paren = len(line_text)

            if name_start <= col <= close_paren:
                # Prefer the innermost call if nested, or exact span containing cursor
                if best_span is None or (close_paren - name_start) <= (best_span[1] - best_span[0]):
                    best_span = (name_start, close_paren)

        if best_span is None:
            return self._select_word_protected(event)

        start_idx = f"{line_num}.{best_span[0]}"
        end_idx = f"{line_num}.{best_span[1]}"
        self._clear_protected_highlight()
        self.protected_range = (start_idx, end_idx)
        self.text.tag_add("protected_hl", start_idx, end_idx)
        self.text.tag_raise("protected_hl")
        self._update_cursor_status()
        return "break"

    def _on_text_key_press(self, event):
        if not self.protected_range:
            return
        # Ignore modifier combos (Ctrl+C, Ctrl+V, Ctrl+A, Ctrl+Q, Ctrl+E, etc.)
        if (event.state & 0x4) or (event.state & 0x20000):
            return
        nav_keys = {
            "Shift_L", "Shift_R", "Control_L", "Control_R", "Alt_L", "Alt_R",
            "Caps_Lock", "Num_Lock", "Scroll_Lock", "Escape",
            "F1", "F2", "F3", "F4", "F5", "F6", "F7", "F8", "F9", "F10", "F11", "F12",
            "Up", "Down", "Left", "Right", "Home", "End", "Prior", "Next"
        }
        if event.keysym in nav_keys:
            return

        start, end = self.protected_range
        self.text.delete(start, end)
        self._clear_protected_highlight()
        self.text.mark_set("insert", start)

        if event.keysym in ("BackSpace", "Delete"):
            self._on_content_changed()
            self._update_cursor_status()
            return "break"
        if event.keysym in ("Return", "KP_Enter"):
            self.text.insert(start, "\n")
            self._on_content_changed()
            self._update_cursor_status()
            return "break"
        if event.keysym == "Tab":
            self.text.insert(start, "\t")
            self._on_content_changed()
            self._update_cursor_status()
            return "break"
        if event.char and len(event.char) == 1 and ord(event.char) >= 32:
            self.text.insert(start, event.char)
            self._on_content_changed()
            self._update_cursor_status()
            return "break"

    def _update_cursor_status(self):
        try:
            pos = self.text.index("insert")
            ln, col = pos.split(".")
            sel_info = ""
            if self.protected_range:
                s, e = self.protected_range
                sel_len = len(self.text.get(s, e))
                sel_info = f"  |  Selected: {sel_len} chars"
            self.bottom_right_lbl.config(text=f"Ln {ln}, Col {int(col) + 1}{sel_info}  |  UTF-8")
        except Exception:
            pass

    def _is_click_inside_protected_geometry(self, event) -> bool:
        if not self.protected_range:
            return False
        start, end = self.protected_range

        last_dline = self.text.dlineinfo("end-1c")
        if last_dline and event.y > (last_dline[1] + last_dline[3]):
            return False

        clicked_idx = self.text.index(f"@{event.x},{event.y}")
        if not (self.text.compare(start, "<=", clicked_idx) and self.text.compare(clicked_idx, "<=", end)):
            return False

        if self.text.compare(clicked_idx, "==", end):
            last_char_idx = self.text.index(f"{end}-1c")
            last_bbox = self.text.bbox(last_char_idx)
            if last_bbox:
                char_right_edge = last_bbox[0] + last_bbox[2]
                if event.x > char_right_edge:
                    return False
            else:
                return False

        return True

    def _on_text_mouse_down(self, event):
        if self._is_click_inside_protected_geometry(event):
            return "break"
        self._clear_protected_highlight()
        self.is_dragging = False

    def _on_text_mouse_drag(self, event):
        if self.protected_range:
            return "break"
        self.is_dragging = True

    def _on_text_mouse_up(self, event):
        if self.protected_range:
            return "break"
        try:
            sel_start = self.text.index("sel.first")
            sel_end = self.text.index("sel.last")
            if sel_start != sel_end:
                self.protected_range = (sel_start, sel_end)
                self.text.tag_remove("protected_hl", "1.0", tk.END)
                self.text.tag_add("protected_hl", sel_start, sel_end)
                self.text.tag_raise("protected_hl")
                self.text.tag_remove("sel", "1.0", tk.END)
                self._update_cursor_status()
        except tk.TclError:
            pass
        self.is_dragging = False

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
            self._update_cursor_status()
            return "break"

    def _clear_protected_highlight(self):
        self.protected_range = None
        self.text.tag_remove("protected_hl", "1.0", tk.END)
        self.text.tag_remove("sel", "1.0", tk.END)

    def _snapshot_saved_state(self):
        content = self.text.get("1.0", "end-1c")
        self.saved_lines = content.splitlines()

    def _has_unsaved_changes(self) -> bool:
        return self.text.get("1.0", "end-1c").splitlines() != self.saved_lines

    def _create_backup(self, tag: str):
        if not self.file_path or not os.path.isfile(self.file_path):
            return
        try:
            base = os.path.basename(self.file_path)
            stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            bak_name = f"{base}.{stamp}_{tag}.bak"
            bak_path = os.path.join(self.backup_dir, bak_name)
            shutil.copy2(self.file_path, bak_path)

            all_baks = sorted(
                [os.path.join(self.backup_dir, f) for f in os.listdir(self.backup_dir) if f.endswith(".bak")],
                key=os.path.getmtime
            )
            for old_bak in all_baks[:-40]:
                try:
                    os.remove(old_bak)
                except OSError:
                    pass
        except Exception:
            pass

    def _on_content_changed(self):
        self._apply_marker_tags()
        self._redraw_gutter()

    def _on_text_scroll(self, first, last):
        self.scrollbar.set(first, last)
        self._redraw_gutter()

    def _on_scrollbar(self, *args):
        self.text.yview(*args)
        self._redraw_gutter()

    def _on_gutter_click(self, event):
        idx = self.text.index(f"@0,{event.y}")
        line_num = int(idx.split(".")[0])
        if line_num in self.marked_lines:
            self.marked_lines.remove(line_num)
        else:
            self.marked_lines.add(line_num)
        self._apply_marker_tags()
        self._redraw_gutter()

    def toggle_current_line_marker(self):
        line_num = int(self.text.index("insert").split(".")[0])
        if line_num in self.marked_lines:
            self.marked_lines.remove(line_num)
        else:
            self.marked_lines.add(line_num)
        self._apply_marker_tags()
        self._redraw_gutter()

    def jump_next_marker(self):
        if not self.marked_lines:
            return
        cur_line = int(self.text.index("insert").split(".")[0])
        sorted_marks = sorted(self.marked_lines)
        target = next((m for m in sorted_marks if m > cur_line), sorted_marks[0])
        self.text.mark_set("insert", f"{target}.0")
        self.text.see(f"{target}.0")
        self._redraw_gutter()
        self._update_cursor_status()

    def _apply_marker_tags(self):
        self.text.tag_remove("marked_line", "1.0", tk.END)
        total_lines = int(self.text.index("end-1c").split(".")[0])
        for line_num in list(self.marked_lines):
            if 1 <= line_num <= total_lines:
                self.text.tag_add("marked_line", f"{line_num}.0", f"{line_num}.end+1c")
            else:
                self.marked_lines.discard(line_num)

    def _redraw_gutter(self):
        self.gutter.delete("all")
        i = self.text.index("@0,0")
        while True:
            dline = self.text.dlineinfo(i)
            if dline is None:
                break
            y = dline[1]
            h = dline[3]
            line_num = int(str(i).split(".")[0])
            cur_text = self.text.get(f"{line_num}.0", f"{line_num}.end")

            saved_text = self.saved_lines[line_num - 1] if (line_num - 1) < len(self.saved_lines) else None
            if saved_text != cur_text:
                self.gutter.create_rectangle(60, y, 63, y + h, fill=self.edited_bar, outline="")

            if line_num in self.marked_lines:
                cy = y + (h // 2)
                self.gutter.create_oval(7, cy - 4, 15, cy + 4, fill=self.accent_cyan, outline="")

            num_color = self.accent_cyan if line_num in self.marked_lines else self.muted_fg
            self.gutter.create_text(52, y + (h // 2), anchor="e", text=str(line_num), fill=num_color, font=self.editor_font)

            i = self.text.index(f"{i}+1line")

    # Search (Ctrl+F)
    def toggle_search(self):
        if self.search_visible:
            self.hide_search()
        else:
            self.hide_goto()
            self.search_frame.pack(side=tk.TOP, fill=tk.X, after=self.top_bar)
            self.search_visible = True
            self.search_entry.focus_set()
            self.search_entry.select_range(0, tk.END)
            self._run_search()

    def hide_search(self):
        if self.search_visible:
            self.search_frame.pack_forget()
            self.search_visible = False
            self.text.tag_remove("search_hit", "1.0", tk.END)
            self.text.focus_set()

    # Go To Line (Ctrl+G)
    def toggle_goto(self):
        if self.goto_visible:
            self.hide_goto()
        else:
            self.hide_search()
            self.goto_frame.pack(side=tk.TOP, fill=tk.X, after=self.top_bar)
            self.goto_visible = True
            self.goto_entry.focus_set()
            self.goto_entry.select_range(0, tk.END)

    def hide_goto(self):
        if self.goto_visible:
            self.goto_frame.pack_forget()
            self.goto_visible = False
            self.text.focus_set()

    def _submit_goto(self):
        raw = self.goto_var.get().strip()
        if raw.isdigit():
            target = max(1, int(raw))
            total_lines = int(self.text.index("end-1c").split(".")[0])
            target = min(target, total_lines)
            self._jump_to_line(target)
            self.hide_goto()

    def _on_window_focus_out(self, event):
        if event.widget == self.root and self.root.focus_displayof() is None:
            self.hide_search()
            self.hide_goto()

    def _run_search(self):
        self.text.tag_remove("search_hit", "1.0", tk.END)
        for child in self.rows_bar.winfo_children():
            child.destroy()

        query = self.search_var.get()
        if not query:
            self.search_count_lbl.config(text="")
            return

        start = "1.0"
        matches = []
        matching_rows = []
        seen_rows = set()

        while True:
            pos = self.text.search(query, start, stopindex=tk.END, nocase=True)
            if not pos:
                break
            end = f"{pos}+{len(query)}c"
            self.text.tag_add("search_hit", pos, end)
            matches.append(pos)
            row_num = int(pos.split(".")[0])
            if row_num not in seen_rows:
                seen_rows.add(row_num)
                matching_rows.append(row_num)
            start = end

        self.search_count_lbl.config(text=f"{len(matches)} matches across {len(matching_rows)} rows")

        if matching_rows:
            tk.Label(self.rows_bar, text="Rows:", bg=self.bg_bar, fg=self.muted_fg, font=self.ui_font).pack(side=tk.LEFT, padx=(0, 4))
            for r in matching_rows[:25]:
                btn = tk.Button(
                    self.rows_bar, text=f"L{r}",
                    command=lambda line=r: self._jump_to_line(line),
                    bg="#132234", fg=self.accent_cyan, activebackground="#1d3550",
                    relief=tk.FLAT, bd=0, padx=6, pady=1, font=self.ui_font, cursor="hand2"
                )
                btn.pack(side=tk.LEFT, padx=2)
            if len(matching_rows) > 25:
                tk.Label(self.rows_bar, text=f"+{len(matching_rows) - 25} more", bg=self.bg_bar, fg=self.muted_fg, font=self.ui_font).pack(side=tk.LEFT, padx=4)

    def _jump_to_line(self, line_num: int):
        self.text.mark_set("insert", f"{line_num}.0")
        self.text.see(f"{line_num}.0")
        self._redraw_gutter()
        self._update_cursor_status()

    def jump_search(self, direction: int):
        query = self.search_var.get()
        if not query:
            return
        cur = self.text.index("insert")
        if direction > 0:
            pos = self.text.search(query, f"{cur}+1c", stopindex=tk.END, nocase=True)
            if not pos:
                pos = self.text.search(query, "1.0", stopindex=tk.END, nocase=True)
        else:
            pos = self.text.search(query, cur, stopindex="1.0", backwards=True, nocase=True)
            if not pos:
                pos = self.text.search(query, tk.END, stopindex="1.0", backwards=True, nocase=True)
        if pos:
            self.text.mark_set("insert", pos)
            self.text.see(pos)
            self._redraw_gutter()
            self._update_cursor_status()

    def open_file(self, path=None, skip_switch_save=False):
        if not path:
            path = filedialog.askopenfilename(
                title="Open File",
                filetypes=[("Lua & Text Files", "*.lua *.txt *.toc *.xml *.md"), ("All Files", "*.*")]
            )
        if not path or not os.path.isfile(path):
            return

        if not skip_switch_save and self.file_path and os.path.abspath(self.file_path) != os.path.abspath(path):
            if self._has_unsaved_changes():
                self._create_backup("preswitch")
                self.save_file(silent=True, make_backup=False)

        with open(path, "r", encoding="utf-8", errors="replace") as f:
            content = f.read()

        self.file_path = path
        self._create_backup("onopen")

        self._clear_protected_highlight()
        self.marked_lines.clear()
        self.text.delete("1.0", tk.END)
        self.text.insert("1.0", content)
        self.text.edit_reset()
        self._snapshot_saved_state()
        self._redraw_gutter()
        self._update_cursor_status()
        fname = os.path.basename(path)
        self.root.title(f"AmelieNotepad - {fname}")
        self.status_label.config(text=f"Loaded: {fname}  |  Backup saved", fg=self.accent_cyan)
        self.bottom_left_lbl.config(text=f"AmelieNotepad v15  |  {fname}  |  Ctrl+Q: Word  |  Ctrl+E: Func()")

    def save_file(self, silent=False, make_backup=True):
        if not self.file_path:
            if silent:
                return
            path = filedialog.asksaveasfilename(
                title="Save File",
                defaultextension=".lua",
                filetypes=[("Lua Files", "*.lua"), ("Text Files", "*.txt"), ("All Files", "*.*")]
            )
            if not path:
                return
            self.file_path = path
            self.root.title(f"AmelieNotepad - {os.path.basename(path)}")

        if make_backup and self._has_unsaved_changes():
            self._create_backup("presave")

        content = self.text.get("1.0", "end-1c")
        with open(self.file_path, "w", encoding="utf-8", newline="\n") as f:
            f.write(content)
        self._snapshot_saved_state()
        self._redraw_gutter()
        fname = os.path.basename(self.file_path)
        self.status_label.config(text=f"Saved: {fname}", fg=self.accent_cyan)

    def _on_close(self):
        if self.file_path and self._has_unsaved_changes():
            self._create_backup("onexit")
            self.save_file(silent=True, make_backup=False)
        self.root.destroy()


def try_forward_to_existing_instance(target_path: str) -> bool:
    try:
        sock = socket.create_connection(("127.0.0.1", AmelieNotepad.IPC_PORT), timeout=0.35)
        sock.sendall((target_path or "__FOCUS__").encode("utf-8"))
        sock.close()
        return True
    except OSError:
        return False


if __name__ == "__main__":
    if sys.platform == "win32":
        try:
            import ctypes
            ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID("Amelie.AmelieNotepad.App.15")
        except Exception:
            pass

    arg_file = sys.argv[1] if len(sys.argv) > 1 else ""
    if try_forward_to_existing_instance(arg_file):
        sys.exit(0)

    app_root = tk.Tk()
    editor = AmelieNotepad(app_root, initial_file=arg_file if arg_file else None)
    app_root.mainloop()
