import sys
import tkinter as tk
from an_skins import OPACITY_STEPS, SKINS, SKIN_ORDER, UNIVERSAL_SEARCH_MISMATCH


class ThemeMixin:
    def _apply_opacity(self, value, save=True):
        self.opacity = max(0.60, min(1.0, float(value)))
        try:
            self.root.attributes("-alpha", self.opacity)
        except Exception:
            pass
        if hasattr(self, "opacity_btn"):
            self.opacity_btn.configure(text=f"{int(round(self.opacity * 100))}%")
        if save:
            self._save_settings()

    def cycle_opacity(self):
        current_pct = int(round(self.opacity * 100))
        steps_pct = [int(round(v * 100)) for v in OPACITY_STEPS]
        next_idx = 0
        for i, p in enumerate(steps_pct):
            if p > current_pct:
                next_idx = i
                break
        self._apply_opacity(OPACITY_STEPS[next_idx], save=True)

    @staticmethod
    def _hex_to_colorref(hex_color):
        c = (hex_color or "#000000").lstrip("#")
        if len(c) != 6:
            return 0
        r, g, b = int(c[0:2], 16), int(c[2:4], 16), int(c[4:6], 16)
        return (b << 16) | (g << 8) | r

    def _apply_dwm_colors(self):
        if sys.platform != "win32":
            return
        try:
            import ctypes
            dwmapi = ctypes.windll.dwmapi
            hwnd = self._get_top_hwnd()
            s = self.skin
            corner = ctypes.c_int(2)
            border_ref = ctypes.c_uint32(0xFFFFFFFE)
            caption_ref = ctypes.c_uint32(self._hex_to_colorref(s["bg_panel"]))
            dwmapi.DwmSetWindowAttribute(hwnd, 33, ctypes.byref(corner), ctypes.sizeof(corner))
            dwmapi.DwmSetWindowAttribute(hwnd, 34, ctypes.byref(border_ref), ctypes.sizeof(border_ref))
            dwmapi.DwmSetWindowAttribute(hwnd, 35, ctypes.byref(caption_ref), ctypes.sizeof(caption_ref))
        except Exception:
            pass

    def _apply_skin(self, skin_key, save=True, use_skin_alpha=True):
        if skin_key not in SKINS:
            return
        self.current_skin_key = skin_key
        s = self.skin
        self.text.tag_remove("save_flash", "1.0", tk.END)

        self.editor_font = self._resolve_font(s["editor_font"])
        self.gutter_font = self._resolve_font(s["gutter_font"])
        self.ui_font = self._resolve_font(s["ui_font"])
        self.ui_font_bold = self._resolve_font(s["ui_font_bold"])

        self.root.configure(bg=s["bg_main"])
        self.outer_frame.configure(bg=s["bg_main"])
        self.outer_frame.pack_configure(padx=0, pady=0)
        if hasattr(self, "_edge_bars"):
            for bar in self._edge_bars.values():
                bar.configure(bg=s["bg_main"])
        self._apply_dwm_colors()

        self.title_bar.configure(bg=s["bg_panel"])
        self.title_lbl.configure(bg=s["bg_panel"], fg=s["accent"], font=self.ui_font_bold)
        for btn in (self.min_win_btn, self.close_win_btn):
            btn.configure(bg=s["bg_panel"], fg=s["title_fg"], activebackground=s["bg_input"], activeforeground=s["accent"], font=self.ui_font_bold)

        self.top_bar.configure(bg=s["bg_panel"])
        if hasattr(self, "primary_taskbar") and self.primary_taskbar.winfo_exists():
            self.primary_taskbar.configure(bg=s["bg_panel"])
        self._tab_highlight_on = True
        if (getattr(self, "multi_file_mode", False) or getattr(self, "_multifile_armed", False)) and getattr(self, "tab_bar", None) is not None:
            self._rebuild_tab_bar()
        if hasattr(self, "_sync_cube2_row"):
            self._sync_cube2_row()
        self._refresh_cube_indicator_styles()
        self.top_border.configure(bg=s["bg_main"])
        self.editor_container.configure(bg=s["bg_main"])
        self.gutter.configure(bg=s["gutter_bg"])
        self.gutter_divider.configure(bg=s["gutter_divider"])

        btn_fg = s["text_fg"]
        btn_cfg = {
            "bg": s["bg_panel"], "fg": btn_fg,
            "activebackground": s["bg_input"], "activeforeground": s["accent"], "font": self.ui_font,
        }
        for b in self.top_buttons + [
            self.bear_toggle_btn, self.skin_btn, self.save_as_btn, self.opacity_btn,
            self.search_prev_btn, self.search_next_btn, self.search_close_btn,
            self.goto_jump_btn, self.goto_close_btn,
        ]:
            b.configure(**btn_cfg)

        self.skin_btn.configure(text="Skins")
        self.bear_toggle_btn.configure(text="Bear: ON" if self.bear_toggle_on else "Bear: OFF")
        for frame_name in ("bear_stack", "pin_stack"):
            frame = getattr(self, frame_name, None)
            if frame is not None and frame.winfo_exists():
                frame.configure(bg=s["bg_panel"])
        self._refresh_pin_button_style()
        self._refresh_lock_button_style()
        self._refresh_cube_indicator_styles()
        if hasattr(self, "sync_toggle_lamps"):
            self.sync_toggle_lamps()
        if hasattr(self, "_apply_scrollbar_skin_88"):
            self._apply_scrollbar_skin_88()

        self.top_hint.configure(bg=s["bg_panel"], fg=s["muted_fg"], font=self.ui_font)
        if hasattr(self, "sel_lbl") and self.sel_lbl.winfo_exists():
            self.sel_lbl.configure(bg=s["bg_panel"], fg=s["accent"], font=self.ui_font_bold)
        self.floating_bear.configure(bg=s["bg_panel"])

        self.search_bar.configure(bg=s["bg_panel"])
        self.search_border.configure(bg=s["bg_main"])
        search_font = (self.ui_font[0], 11)
        search_bold = (self.ui_font[0], 11, "bold")
        self.search_lbl.configure(bg=s["bg_panel"], fg=s["accent"], font=search_bold)
        self.search_entry.configure(bg=s["bg_input"], fg=s["title_fg"], insertbackground=s["accent"], selectbackground=s["highlight_bg"], selectforeground=s["highlight_fg"], font=search_font)
        self.search_count_lbl.configure(bg=s["bg_panel"], fg=s["title_fg"], font=search_bold)

        self.goto_bar.configure(bg=s["bg_panel"])
        self.goto_border.configure(bg=s["bg_main"])
        self.goto_lbl.configure(bg=s["bg_panel"], fg=s["accent"], font=self.ui_font_bold)
        self.goto_entry.configure(bg=s["bg_input"], fg=s["text_fg"], insertbackground=s["accent"], selectbackground=s["highlight_bg"], selectforeground=s["highlight_fg"], font=self.ui_font)

        self._update_cursor_status()
        self._update_title()
        self._hide_bear_card()

        self.bg_canvas.configure(bg=s["bg_main"])
        self.text.configure(
            bg=s["bg_main"], fg=s["text_fg"], font=self.editor_font,
            spacing1=s["line_spacing"], spacing3=s["line_spacing"],
            insertbackground=s["accent"], insertwidth=3, selectbackground=s["highlight_bg"], selectforeground=s["highlight_fg"],
        )
        self._sync_bg_canvas()

        self.text.tag_configure(
            "protected_hl",
            background=s["highlight_bg"],
            foreground=s["highlight_fg"],
            relief=tk.FLAT,
            borderwidth=0,
        )
        self.text.tag_configure(
            "protected_hl_blur",
            background=s["highlight_bg"],
            foreground=s["highlight_fg"],
            relief=tk.FLAT,
            borderwidth=0,
        )
        self.text.tag_configure("marked_line", background=s["marker_row_bg"])
        core_key = self._active_core_key()
        lit_hex, dim_hex = self.CORE_COLORS.get(core_key, (s["highlight_bg"], s["highlight_fg"]))
        self.text.tag_configure("search_hit", background="#e858c8", foreground="#16071d")
        self.text.tag_configure("search_active", background="#78c85a", foreground="#0c170b")
        self.text.tag_raise("search_hit")
        self.text.tag_raise("search_active")
        self.text.tag_configure("search_mismatch_bright", **UNIVERSAL_SEARCH_MISMATCH["bright_red_violet"])
        self.text.tag_configure("search_mismatch_dim", **UNIVERSAL_SEARCH_MISMATCH["frog_green_dim"])
        self.text.tag_raise("search_mismatch_bright")
        self.text.tag_raise("search_mismatch_dim")

        target_alpha = s.get("alpha", 0.85) if use_skin_alpha else self.opacity
        self._apply_opacity(target_alpha, save=False)

        if hasattr(self, "_apply_core_theme_colors"):
            self._apply_core_theme_colors()
        else:
            self._refresh_cube_indicator_styles()
        self.text.tag_configure("search_hit", background="#7c3aed", foreground="#f5ebff")
        self.text.tag_configure("search_active", background="#c81d77", foreground="#fff0f8")
        self.text.tag_raise("search_hit")
        self.text.tag_raise("search_active")
        self.text.tag_raise("search_mismatch_bright")
        self.text.tag_raise("search_mismatch_dim")
        self.root.after_idle(self._redraw_gutter)
        if save:
            self._save_settings()
    def _style_lamp_button(self, btn, label, is_on):
        if btn is None or not btn.winfo_exists():
            return
        s = self.skin
        btn.configure(
            text=label,
            fg=s["accent"] if is_on else s["muted_fg"],
            bg=s["bg_input"] if is_on else s["bg_panel"],
            activebackground=s["bg_input"],
            activeforeground=s["accent"],
            font=self.ui_font,
            highlightthickness=0,
        )

    def _refresh_gutter_9k_style(self):
        numbers_visible = not bool(getattr(self, "gutter_compact_over_9k", False))
        self._style_lamp_button(getattr(self, "gutter_9k_btn", None), ">9k", numbers_visible)

    def sync_toggle_lamps(self):
        s = self.skin
        scroll_on = bool(getattr(self, "scrollbars_88_enabled", False))
        numbers_on = not bool(getattr(self, "gutter_compact_over_9k", False))
        for btn, label, is_on in (
            (getattr(self, "gutter_9k_btn", None), ">9k", numbers_on),
            (getattr(self, "scroll_88_btn", None), "/ 88", scroll_on),
        ):
            if btn is None or not btn.winfo_exists():
                continue
            btn.configure(
                text=label,
                fg=s["accent"] if is_on else s["muted_fg"],
                bg=s["bg_input"] if is_on else s["bg_panel"],
                activebackground=s["bg_input"],
                activeforeground=s["accent"],
                font=self.ui_font,
                highlightthickness=0,
            )

    def _build_skin_menu(self):
        menu = tk.Menu(self.root, tearoff=0)
        for key in SKIN_ORDER:
            menu.add_command(label=SKINS[key]["label"], command=lambda k=key: self._apply_skin(k, save=True, use_skin_alpha=True))
        self.skin_menu = menu

    def _show_skin_menu(self):
        if getattr(self, "skin_menu", None) is None:
            self._build_skin_menu()
        x = self.skin_btn.winfo_rootx()
        y = self.skin_btn.winfo_rooty() + self.skin_btn.winfo_height()
        try:
            self.skin_menu.tk_popup(x, y)
        finally:
            self.skin_menu.grab_release()

    def _refresh_pin_button_style(self):
        s = self.skin
        bear_bg = self.bear_toggle_btn.cget("bg")
        bear_fg = self.bear_toggle_btn.cget("fg")
        bear_abg = self.bear_toggle_btn.cget("activebackground")
        bear_afg = self.bear_toggle_btn.cget("activeforeground")
        bear_font = self.bear_toggle_btn.cget("font")
        self.pin_btn.configure(
            text="Pin: ON" if self.always_on_top else "Pin: OFF",
            bg=bear_bg,
            fg=bear_fg if self.always_on_top else s["muted_fg"],
            activebackground=bear_abg,
            activeforeground=bear_afg,
            font=bear_font,
        )

    def _set_win32_topmost(self, state):
        try:
            import ctypes
            hwnd = self._get_top_hwnd()
            flag = -1 if state else -2
            ctypes.windll.user32.SetWindowPos(hwnd, flag, 0, 0, 0, 0, 0x0002 | 0x0001 | 0x0010 | 0x0040)
        except Exception:
            pass

    def _schedule_topmost_guard(self):
        if self._topmost_guard_job is not None:
            try:
                self.root.after_cancel(self._topmost_guard_job)
            except Exception:
                pass
        self._topmost_guard_job = self.root.after(250, self._topmost_guard_tick)

    def _topmost_guard_tick(self):
        self._topmost_guard_job = None
        try:
            if self.always_on_top and self.root.state() != "iconic":
                import ctypes
                hwnd = self._get_top_hwnd()
                ex_style = ctypes.windll.user32.GetWindowLongW(hwnd, -20)
                if not (ex_style & 0x00000008):
                    self.root.attributes("-topmost", True)
                    self._set_win32_topmost(True)
        except Exception:
            pass
        self._schedule_topmost_guard()

    def _apply_topmost(self, state, save=True):
        self.always_on_top = bool(state)
        try:
            self.root.attributes("-topmost", self.always_on_top)
        except Exception:
            pass
        self._set_win32_topmost(self.always_on_top)
        self._refresh_pin_button_style()
        if save:
            self._save_settings()

    def toggle_topmost(self):
        self._apply_topmost(not self.always_on_top, save=True)

    def _show_bear_card(self, _event=None):
        return "break"

    def _hide_bear_card(self, _event=None):
        return "break"
