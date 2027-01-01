import os
import sys
import tkinter as tk


class WindowMixin:
    def _apply_window_icons(self):
        png_candidates = [
            os.path.join(self.res_dir, "AmelieNotepad.png"),
            os.path.join(self.app_dir, "AmelieNotepad.png"),
            os.path.join(self.app_dir, "dist", "AmelieNotepad.png"),
        ]
        png_path = next((p for p in png_candidates if os.path.isfile(p)), None)

        ico_candidates = [
            os.path.join(self.res_dir, "AmelieNotepad.ico"),
            os.path.join(self.app_dir, "AmelieNotepad.ico"),
            os.path.join(self.app_dir, "dist", "AmelieNotepad.ico"),
        ]
        ico_path = next((p for p in ico_candidates if os.path.isfile(p)), None)

        self._status_icon = None
        self._title_logo_icon = None
        self._bear_btn_icon = None
        self._taskbar_icon_img = None

        if png_path:
            try:
                full_img = tk.PhotoImage(file=png_path)
                self._full_icon_img = full_img
                self._taskbar_icon_img = full_img
                self.root.iconphoto(True, full_img)

                status_factor = max(1, full_img.width() // 16)
                self._status_icon = full_img.subsample(status_factor, status_factor)

                logo_factor = max(1, full_img.width() // 20)
                self._title_logo_icon = full_img.subsample(logo_factor, logo_factor)

                loaded = self._load_bear_image() if self.bear_toggle_on else None
                if loaded is not None:
                    self._bear_btn_icon = loaded
                else:
                    btn_factor = max(1, full_img.width() // 96)
                    self._bear_btn_icon = full_img.subsample(btn_factor, btn_factor)
            except Exception:
                pass

        if ico_path and sys.platform == "win32":
            try:
                self.root.iconbitmap(default=ico_path)
            except Exception:
                pass
            try:
                import ctypes
                user32 = ctypes.windll.user32
                hwnd = self._get_top_hwnd()
                IMAGE_ICON = 1
                LR_LOADFROMFILE = 0x00000010
                WM_SETICON = 0x0080
                ICON_SMALL = 0
                ICON_BIG = 1
                hicon_sm = user32.LoadImageW(0, ico_path, IMAGE_ICON, 16, 16, LR_LOADFROMFILE)
                hicon_bg = user32.LoadImageW(0, ico_path, IMAGE_ICON, 32, 32, LR_LOADFROMFILE)
                if hicon_sm:
                    self._hicon_sm = hicon_sm
                    user32.SendMessageW(hwnd, WM_SETICON, ICON_SMALL, hicon_sm)
                if hicon_bg:
                    self._hicon_bg = hicon_bg
                    user32.SendMessageW(hwnd, WM_SETICON, ICON_BIG, hicon_bg)
            except Exception:
                pass

    def _get_top_hwnd(self):
        try:
            import ctypes
            wid = self.root.winfo_id()
            top = ctypes.windll.user32.GetAncestor(wid, 2)
            return top if top else wid
        except Exception:
            return self.root.winfo_id()

    def _ensure_bear_card(self):
        s = self.skin
        if getattr(self, "_bear_card", None) is not None and self._bear_card.winfo_exists():
            return self._bear_card
        card = tk.Toplevel(self.root)
        card.withdraw()
        card.overrideredirect(True)
        card.configure(bg=s["border"])
        if self.always_on_top:
            card.attributes("-topmost", True)
        try:
            card.attributes("-alpha", min(1.0, max(0.82, self.opacity)))
        except Exception:
            pass
        inner = tk.Frame(card, bg=s["bg_panel"], padx=10, pady=8)
        inner.pack(fill=tk.BOTH, expand=True, padx=1, pady=1)
        title = tk.Label(inner, text="Bear.gif", bg=s["bg_panel"], fg=s["title_fg"], font=self.ui_font_bold, anchor="w")
        title.pack(fill=tk.X)
        mode_txt = "Search / Locked" if self.file_locked else "Search / Ready"
        sub = tk.Label(inner, text=mode_txt, bg=s["bg_panel"], fg=s["muted_fg"], font=self.ui_font, anchor="w")
        sub.pack(fill=tk.X)
        card._inner = inner
        card._title = title
        card._sub = sub
        self._bear_card = card
        return card

    def _show_bear_card(self, _event=None):
        card = self._ensure_bear_card()
        s = self.skin
        card.configure(bg=s["border"])
        card._inner.configure(bg=s["bg_panel"])
        card._title.configure(bg=s["bg_panel"], fg=s["title_fg"], font=self.ui_font_bold)
        card._sub.configure(
            text="Search / Locked" if self.file_locked else "Search / Ready",
            bg=s["bg_panel"],
            fg=s["accent"] if self.file_locked else s["muted_fg"],
            font=self.ui_font,
        )
        card.update_idletasks()
        x = self.floating_bear.winfo_rootx() - card.winfo_reqwidth() - 8
        y = self.floating_bear.winfo_rooty() + (self.floating_bear.winfo_height() // 2) - (card.winfo_reqheight() // 2)
        card.geometry(f"+{max(0, x)}+{max(0, y)}")
        card.deiconify()

    def _hide_bear_card(self, _event=None):
        card = getattr(self, "_bear_card", None)
        if card is not None:
            try:
                if card.winfo_exists():
                    card.withdraw()
            except Exception:
                pass

    def _enable_resizable_taskbar_window(self):
        if sys.platform != "win32":
            return
        try:
            import ctypes

            user32 = ctypes.windll.user32
            hwnd = self._get_top_hwnd()

            GWL_STYLE = -16
            GWL_EXSTYLE = -20
            WS_THICKFRAME = 0x00040000
            WS_MINIMIZEBOX = 0x00020000
            WS_MAXIMIZEBOX = 0x00010000
            WS_EX_APPWINDOW = 0x00040000
            WS_EX_TOOLWINDOW = 0x00000080

            WS_CAPTION = 0x00C00000
            WS_DLGFRAME = 0x00400000
            WS_BORDER = 0x00800000
            style = user32.GetWindowLongW(hwnd, GWL_STYLE)
            style = (style | WS_THICKFRAME | WS_MINIMIZEBOX | WS_MAXIMIZEBOX) & ~(WS_CAPTION | WS_DLGFRAME | WS_BORDER)
            user32.SetWindowLongW(hwnd, GWL_STYLE, style)

            try:
                dwmapi = ctypes.windll.dwmapi
                DWMWA_WINDOW_CORNER_PREFERENCE = 33
                DWMWCP_ROUND = 2

                corner = ctypes.c_int(DWMWCP_ROUND)
                dwmapi.DwmSetWindowAttribute(
                    hwnd, DWMWA_WINDOW_CORNER_PREFERENCE, ctypes.byref(corner), ctypes.sizeof(corner)
                )

                self._apply_dwm_colors()
            except Exception:
                pass

            ex_style = user32.GetWindowLongW(hwnd, GWL_EXSTYLE)
            ex_style = (ex_style | WS_EX_APPWINDOW) & ~WS_EX_TOOLWINDOW
            user32.SetWindowLongW(hwnd, GWL_EXSTYLE, ex_style)

            WM_NCCALCSIZE = 0x0083
            WM_NCACTIVATE = 0x0086
            GWL_WNDPROC = -4

            is_64 = ctypes.sizeof(ctypes.c_void_p) == 8
            LRESULT = ctypes.c_longlong if is_64 else ctypes.c_long
            WPARAM = ctypes.c_ulonglong if is_64 else ctypes.c_ulong
            LPARAM = ctypes.c_longlong if is_64 else ctypes.c_long
            WNDPROC = ctypes.WINFUNCTYPE(LRESULT, ctypes.c_void_p, ctypes.c_uint, WPARAM, LPARAM)

            SetWindowLongPtr = user32.SetWindowLongPtrW if is_64 else user32.SetWindowLongW
            SetWindowLongPtr.argtypes = [ctypes.c_void_p, ctypes.c_int, WNDPROC]
            SetWindowLongPtr.restype = LRESULT

            CallWindowProc = user32.CallWindowProcW
            CallWindowProc.argtypes = [LRESULT, ctypes.c_void_p, ctypes.c_uint, WPARAM, LPARAM]
            CallWindowProc.restype = LRESULT

            WM_NCHITTEST = 0x0084
            WM_SETCURSOR = 0x0020
            HTLEFT, HTRIGHT, HTTOP, HTTOPLEFT, HTTOPRIGHT = 10, 11, 12, 13, 14
            HTBOTTOM, HTBOTTOMLEFT, HTBOTTOMRIGHT = 15, 16, 17
            BORDER_MARGIN = 6
            CORNER_MARGIN = 12

            user32.LoadCursorW.argtypes = [ctypes.c_void_p, ctypes.c_void_p]
            user32.LoadCursorW.restype = ctypes.c_void_p
            user32.SetCursor.argtypes = [ctypes.c_void_p]
            user32.SetCursor.restype = ctypes.c_void_p
            class RECT(ctypes.Structure):
                _fields_ = [
                    ("left", ctypes.c_long),
                    ("top", ctypes.c_long),
                    ("right", ctypes.c_long),
                    ("bottom", ctypes.c_long),
                ]

            user32.GetWindowRect.argtypes = [ctypes.c_void_p, ctypes.POINTER(RECT)]
            user32.GetWindowRect.restype = ctypes.c_int

            IDC_SIZEWE = 32644
            IDC_SIZENS = 32645
            IDC_SIZENWSE = 32642
            IDC_SIZENESW = 32643
            cur_nwse = user32.LoadCursorW(None, ctypes.c_void_p(IDC_SIZENWSE))
            cur_nesw = user32.LoadCursorW(None, ctypes.c_void_p(IDC_SIZENESW))
            cur_we = user32.LoadCursorW(None, ctypes.c_void_p(IDC_SIZEWE))
            cur_ns = user32.LoadCursorW(None, ctypes.c_void_p(IDC_SIZENS))

            def _hit_test_border(h, lp):
                rect = RECT()
                if not user32.GetWindowRect(h, ctypes.byref(rect)):
                    return None
                val = int(ctypes.c_longlong(lp).value) if is_64 else int(ctypes.c_long(lp).value)
                x = ctypes.c_short(val & 0xFFFF).value
                y = ctypes.c_short((val >> 16) & 0xFFFF).value
                in_left = rect.left <= x < rect.left + CORNER_MARGIN
                in_right = rect.right - CORNER_MARGIN <= x < rect.right
                in_top = rect.top <= y < rect.top + CORNER_MARGIN
                in_bottom = rect.bottom - CORNER_MARGIN <= y < rect.bottom

                if in_top and in_left:
                    return HTTOPLEFT
                if in_top and in_right:
                    return HTTOPRIGHT
                if in_bottom and in_left:
                    return HTBOTTOMLEFT
                if in_bottom and in_right:
                    return HTBOTTOMRIGHT
                return None

            class POINT(ctypes.Structure):
                _fields_ = [("x", ctypes.c_long), ("y", ctypes.c_long)]

            cursor_map = {
                HTTOPLEFT: cur_nwse,
                HTBOTTOMRIGHT: cur_nwse,
                HTTOPRIGHT: cur_nesw,
                HTBOTTOMLEFT: cur_nesw,
                HTLEFT: cur_we,
                HTRIGHT: cur_we,
                HTTOP: cur_ns,
                HTBOTTOM: cur_ns,
            }

            def _borderless_wndproc(h, msg, wparam, lparam):
                prev = self._prev_wndproc
                if not prev:
                    return 0
                try:
                    WM_NCPAINT = 0x0085
                    WM_ENTERIDLE = 0x0121
                    if msg == WM_ENTERIDLE:
                        return CallWindowProc(prev, h, msg, wparam, lparam)
                    if msg == WM_NCACTIVATE:
                        return 1
                    if msg == WM_NCPAINT:
                        return 0
                    if msg == WM_NCCALCSIZE:
                        return 0 if wparam else CallWindowProc(prev, h, msg, wparam, lparam)

                    is_iconic = False
                    try:
                        is_iconic = self.root.state() == "iconic"
                    except Exception:
                        is_iconic = False

                    if msg == WM_NCHITTEST and not is_iconic:
                        hit = _hit_test_border(h, lparam)
                        if hit is not None:
                            return hit
                    if msg == WM_SETCURSOR and not is_iconic:
                        hit_code = int(ctypes.c_long(lparam).value) & 0xFFFF
                        cur = cursor_map.get(hit_code)
                        if cur and hit_code in (HTTOPLEFT, HTTOPRIGHT, HTBOTTOMLEFT, HTBOTTOMRIGHT):
                            user32.SetCursor(cur)
                            return 1
                    return CallWindowProc(prev, h, msg, wparam, lparam)
                except BaseException:
                    try:
                        return CallWindowProc(prev, h, msg, wparam, lparam)
                    except BaseException:
                        return 0

            # Temporarily bypass WndProc subclassing to isolate 0xc0000409 / PyEval_RestoreThread
            prev_proc = 0
            self._wndproc_ref = None
            SWP_FRAMECHANGED = 0x0020
            SWP_NOMOVE = 0x0002
            SWP_NOSIZE = 0x0001
            SWP_NOZORDER = 0x0004
            user32.SetWindowPos(
                hwnd, 0, 0, 0, 0, 0,
                SWP_FRAMECHANGED | SWP_NOMOVE | SWP_NOSIZE | SWP_NOZORDER,
            )
            self.root.update_idletasks()
            self.root.after(20, self._sync_bg_canvas)
        except Exception:
            pass

    def _sync_bg_canvas(self, event=None):
        w = event.width if event else self.bg_canvas.winfo_width()
        h = event.height if event else self.bg_canvas.winfo_height()
        if w <= 1 or h <= 1:
            return
        if getattr(self, "_text_win_id", None) is not None:
            self.bg_canvas.itemconfigure(self._text_win_id, width=w, height=h)

    def _save_if_dirty_quiet(self, backup_tag="presave"):
        try:
            self.root.update_idletasks()
            geom = self.root.geometry()
            if geom and "x" in geom and self.root.state() != "iconic":
                self._save_settings()
        except Exception:
            pass
        if self.current_file and self._has_unsaved_changes():
          self.save_file(silent=True)

    def _minimize_window(self):
        self.hide_search(restore_text_focus=False, clear_tags=False)
        self.hide_goto(restore_text_focus=False)
        if self.current_file and self._has_unsaved_changes():
            self.save_file(silent=True)
        self.root.iconify()

    def _on_window_map(self, _event=None):
        def _on_map_settled():
            self._sync_bg_canvas()
            self._redraw_gutter()
            if self.always_on_top:
                self._set_win32_topmost(True)
            if self.protected_range:
                self._reapply_protected_highlight()

        self.root.after(20, _on_map_settled)

    def _force_win32_text_focus(self):
        if sys.platform == "win32":
            try:
                import ctypes
                user32 = ctypes.windll.user32
                kernel32 = ctypes.windll.kernel32
                hwnd = self._get_top_hwnd()
                fg = user32.GetForegroundWindow()
                fg_tid = user32.GetWindowThreadProcessId(fg, None) if fg else 0
                cur_tid = kernel32.GetCurrentThreadId()
                if fg_tid and fg_tid != cur_tid:
                    user32.AttachThreadInput(fg_tid, cur_tid, True)
                try:
                    user32.SetForegroundWindow(hwnd)
                    user32.SetFocus(self.text.winfo_id())
                finally:
                    if fg_tid and fg_tid != cur_tid:
                        user32.AttachThreadInput(fg_tid, cur_tid, False)
            except Exception:
                pass
        try:
            self.text.configure(insertontime=600, insertofftime=300)
            self.text.focus_force()
        except Exception:
            pass

    def _arm_editor_like_bear(self):
        if self.search_bar.winfo_ismapped():
            self.search_entry.focus_force()
            return False
        if self.goto_bar.winfo_ismapped():
            self.goto_entry.focus_force()
            return False

        target = self.protected_range or getattr(self, "_last_search_match", None)
        self.hide_search(restore_text_focus=False, clear_tags=True)
        self.hide_goto(restore_text_focus=False)
        if target:
            start, end = target
            self._apply_protected_range(start, end)
            self.text.mark_set("insert", end)
            self.text.see(start)
        elif self.protected_range:
            self._reapply_protected_highlight()
        self._force_win32_text_focus()
        return True

    def _activate_from_taskbar(self):
        if self.root.state() != "iconic":
            self.root.lift()
            if self.protected_range:
                self.root.after_idle(self._reapply_protected_highlight)
            self._refresh_cube_indicator_styles()
            if getattr(self, "tab_bar", None) is not None and self.tab_bar.winfo_exists():
                self._rebuild_tab_bar()

    def _flash_activation_target(self, duration_ms=260):
        return
        if self.protected_range:
            start, end = self.protected_range
        elif 0 <= self.current_match_idx < len(self.search_matches):
            start, end = self.search_matches[self.current_match_idx]
        elif getattr(self, "_last_search_match", None):
            start, end = self._last_search_match
        else:
            start, end = "insert linestart", "insert lineend"

        tag = "taskbar_flash"
        self.text.tag_configure(
            tag,
            background=self.skin.get("search_active_bg", "#f59e0b"),
            foreground=self.skin.get("search_active_fg", "#0b101a"),
        )
        self.text.tag_remove(tag, "1.0", tk.END)
        try:
            self.text.tag_add(tag, start, end)
            self.text.tag_raise(tag)
            self.text.see(start)
        except tk.TclError:
            return

        flash_job = getattr(self, "_flash_job", None)
        if flash_job is not None:
            try:
                self.root.after_cancel(flash_job)
            except Exception:
                pass
        self.root.config(cursor="watch")
        self._flash_job = self.root.after(
            duration_ms,
            lambda: (
                self.text.tag_remove(tag, "1.0", tk.END),
                self.root.config(cursor=""),
            ),
        )

    def _start_window_drag(self, event):
        self._win_drag_origin = (
            event.x_root - self.root.winfo_x(),
            event.y_root - self.root.winfo_y(),
        )
        self._drag_target = None
        self._drag_move_job = None
        return "break"

    def _on_window_drag(self, event):
        if not self._win_drag_origin:
            return "break"
        dx, dy = self._win_drag_origin
        self._drag_target = (event.x_root - dx, event.y_root - dy)
        if self._drag_move_job is None:
            self._drag_move_job = self.root.after(12, self._flush_window_drag)
        return "break"

    def _flush_window_drag(self):
        self._drag_move_job = None
        if not self._drag_target:
            return
        x, y = self._drag_target
        if sys.platform == "win32":
            try:
                import ctypes
                hwnd = self._get_top_hwnd()
                SWP_NOSIZE = 0x0001
                SWP_NOZORDER = 0x0004
                SWP_NOACTIVATE = 0x0010
                ctypes.windll.user32.SetWindowPos(
                    hwnd, 0, int(x), int(y), 0, 0,
                    SWP_NOSIZE | SWP_NOZORDER | SWP_NOACTIVATE,
                )
                return
            except Exception:
                pass
        self.root.geometry(f"+{int(x)}+{int(y)}")

    def _stop_window_drag(self, _event=None):
        if self._drag_move_job is not None:
            try:
                self.root.after_cancel(self._drag_move_job)
            except Exception:
                pass
            self._drag_move_job = None
        self._flush_window_drag()
        self._win_drag_origin = None
        self._drag_target = None
        try:
            self._save_settings()
        except Exception:
            pass
        return "break"

    def _start_window_resize(self, event):
        self._resize_origin = (event.x_root, event.y_root, self.root.winfo_width(), self.root.winfo_height())

    def _on_window_resize(self, event):
        if not self._resize_origin:
            return
        sx, sy, sw, sh = self._resize_origin
        w = max(370, int(sw + (event.x_root - sx)))
        h = max(440, int(sh + (event.y_root - sy)))
        self.root.geometry(f"{w}x{h}")

    def _stop_window_resize(self, _event=None):
        self._resize_origin = None
        try:
            self._save_settings()
        except Exception:
            pass

    def _begin_edge_resize(self, edge, event):
        self._edge_resize = {
            "edge": edge,
            "start_x": event.x_root,
            "start_y": event.y_root,
            "x": self.root.winfo_x(),
            "y": self.root.winfo_y(),
            "w": self.root.winfo_width(),
            "h": self.root.winfo_height(),
        }
        
        return "break"

    def _drag_edge_resize(self, event):
        state = getattr(self, "_edge_resize", None)
        if not state:
            return "break"
        edge = state["edge"]
        dx = int(event.x_root - state["start_x"])
        dy = int(event.y_root - state["start_y"])
        min_w, min_h = 370, 440

        x, y, w, h = state["x"], state["y"], state["w"], state["h"]
        if "e" in edge:
            w = max(min_w, state["w"] + dx)
        if "s" in edge:
            h = max(min_h, state["h"] + dy)
        if "w" in edge:
            new_w = max(min_w, state["w"] - dx)
            x = state["x"] + (state["w"] - new_w)
            w = new_w
        if "n" in edge:
            new_h = max(min_h, state["h"] - dy)
            y = state["y"] + (state["h"] - new_h)
            h = new_h

        if (w, h, x, y) != getattr(self, "_last_edge_rect", None):
            self._last_edge_rect = (w, h, x, y)
            if ("w" in edge) or ("n" in edge):
                self.root.geometry(f"{w}x{h}+{x}+{y}")
            else:
                self.root.geometry(f"{w}x{h}")
        return "break"

    def _end_edge_resize(self, event=None):
        try:
            if getattr(self, "_edge_resize", None) is not None:
                self._edge_resize = None
                self._last_edge_rect = None
                try:
                    self._save_settings()
                except Exception:
                    pass
        finally:
            if event is not None and getattr(event, "widget", None) is not None:
                try:
                    event.widget.grab_release()
                except Exception:
                    pass
            self._sync_bg_canvas()
        return "break"
