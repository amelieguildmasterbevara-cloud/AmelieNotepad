import os
import re
import sys
import time
import tkinter as tk


class ClipboardMixin:
    def _set_win32_clipboard(self, text):
        if sys.platform != "win32":
            return False
        try:
            import ctypes
            user32 = ctypes.windll.user32
            kernel32 = ctypes.windll.kernel32

            kernel32.GlobalAlloc.argtypes = [ctypes.c_uint, ctypes.c_size_t]
            kernel32.GlobalAlloc.restype = ctypes.c_void_p
            kernel32.GlobalLock.argtypes = [ctypes.c_void_p]
            kernel32.GlobalLock.restype = ctypes.c_void_p
            kernel32.GlobalUnlock.argtypes = [ctypes.c_void_p]
            kernel32.GlobalUnlock.restype = ctypes.c_int
            kernel32.GlobalFree.argtypes = [ctypes.c_void_p]
            kernel32.GlobalFree.restype = ctypes.c_void_p

            user32.OpenClipboard.argtypes = [ctypes.c_void_p]
            user32.OpenClipboard.restype = ctypes.c_int
            user32.EmptyClipboard.argtypes = []
            user32.EmptyClipboard.restype = ctypes.c_int
            user32.SetClipboardData.argtypes = [ctypes.c_uint, ctypes.c_void_p]
            user32.SetClipboardData.restype = ctypes.c_void_p
            user32.CloseClipboard.argtypes = []
            user32.CloseClipboard.restype = ctypes.c_int

            win_text = text.replace("\r\n", "\n").replace("\n", "\r\n").replace("\x00", "")
            raw = win_text.encode("utf-16-le") + b"\x00\x00"

            GMEM_MOVEABLE = 0x0002
            CF_UNICODETEXT = 13

            h_mem = kernel32.GlobalAlloc(GMEM_MOVEABLE, len(raw))
            if not h_mem:
                return False
            ptr = kernel32.GlobalLock(h_mem)
            if not ptr:
                kernel32.GlobalFree(h_mem)
                return False
            ctypes.memmove(ptr, raw, len(raw))
            kernel32.GlobalUnlock(h_mem)

            opened = False
            for _ in range(5):
                if user32.OpenClipboard(self._get_top_hwnd()):
                    opened = True
                    break
                time.sleep(0.01)
            if not opened:
                kernel32.GlobalFree(h_mem)
                return False
            try:
                user32.EmptyClipboard()
                if not user32.SetClipboardData(CF_UNICODETEXT, h_mem):
                    kernel32.GlobalFree(h_mem)
                    return False

            finally:
                user32.CloseClipboard()
            return True
        except Exception:
            return False

    def _copy_protected_or_sel(self, event=None):
        if event and event.widget in (self.search_entry, self.goto_entry):
            return
        txt = ""
        if self.protected_range:
            txt = self.text.get(*self.protected_range)
        elif self.text.tag_ranges("sel"):
            txt = self.text.get(tk.SEL_FIRST, tk.SEL_LAST)
        if txt:
            self._last_clipboard = txt
            self._last_output_undo = None
            self._push_undo_checkpoint("copy")
            if not self._set_win32_clipboard(txt):
                self.root.clipboard_clear()
                self.root.clipboard_append(txt)
                self.root.update()
        return "break"

    def _cut_protected_or_sel(self, event=None):
        if event and event.widget in (self.search_entry, self.goto_entry):
            return
        if self.file_locked:
            return "break"
        active_range = self._get_active_protected_range()
        if active_range:
            start, end = active_range
        elif self.text.tag_ranges("sel"):
            start, end = self.text.index(tk.SEL_FIRST), self.text.index(tk.SEL_LAST)
        else:
            return "break"
        if self.text.compare(start, "==", end):
            return "break"
        if self.text.compare(start, ">", end):
            start, end = end, start

        txt = self.text.get(start, end)
        if txt:
            self._last_clipboard = txt
            self._push_undo_checkpoint("cut")
            if not self._set_win32_clipboard(txt):
                self.root.clipboard_clear()
                self.root.clipboard_append(txt)
                self.root.update()

        if self._should_preserve_paste_indent():
            self._delete_range_trim_blank_indent(start, end, keep_single_newline=False)
        else:
            self.text.edit_separator()
            self.text.delete(start, end)
            self.text.edit_separator()

        self.text.mark_set("insert", start)
        self.text.mark_set("_undo_start", start)
        self.text.mark_gravity("_undo_start", tk.LEFT)
        self.text.mark_set("_undo_end", start)
        self.text.mark_gravity("_undo_end", tk.RIGHT)
        self._last_output_undo = {
            "start": start,
            "end": start,
            "replaced_text": txt,
            "inserted_text": "",
        }
        self._clear_protected_highlight()
        self._on_content_changed()
        self._update_cursor_status()
        return "break"

    def _should_preserve_paste_indent(self):
        if not self.current_file:
            return True
        base = os.path.basename(self.current_file).lower()
        if base in {"makefile", "gnumakefile"}:
            return False
        ext = os.path.splitext(base)[1]
        return ext not in self.EXACT_PASTE_EXTENSIONS

    def _should_reconcile_single_line_indent(self):
        if not self.current_file:
            return True
        base = os.path.basename(self.current_file).lower()
        if base in {"makefile", "gnumakefile"}:
            return False
        ext = os.path.splitext(base)[1]
        return ext not in (self.EXACT_PASTE_EXTENSIONS - {".py"})

    def _paste_one_step(self, event=None):
        if self.file_locked:
            return "break"
        now = time.monotonic()
        if now - getattr(self, "_last_paste_at", 0.0) < 0.05:
            return "break"
        self._last_paste_at = now
        if self._get_active_protected_range() or self.text.tag_ranges("sel"):
            return self._paste_replace_protected(event)
        clip = self._get_clipboard_text_safe()
        if not clip:
            return "break"
        clip_norm = clip.replace("\r\n", "\n")
        start_idx = self.text.index("insert")
        self.text.insert("insert", clip_norm)
        end_idx = self.text.index("insert")
        self.text.mark_set("_undo_start", start_idx)
        self.text.mark_gravity("_undo_start", tk.LEFT)
        self.text.mark_set("_undo_end", end_idx)
        self.text.mark_gravity("_undo_end", tk.RIGHT)
        self._last_output_undo = {
            "start": start_idx,
            "end": end_idx,
            "replaced_text": "",
            "inserted_text": clip_norm,
        }
        self.text.edit_separator()
        self._on_content_changed()
        self._update_cursor_status()
        return "break"

    def _paste_replace_protected(self, _event=None, force_exact=False):
        if self.file_locked:
            return "break"
        active_range = self._get_active_protected_range()
        used_sel = False
        if active_range:
            start, end = active_range
        elif self.text.tag_ranges("sel"):
            start, end = self.text.index(tk.SEL_FIRST), self.text.index(tk.SEL_LAST)
            used_sel = True
        else:
            return
        if self.text.compare(start, "==", end):
            self._clear_protected_highlight()
            return
        clip = self._get_clipboard_text_safe()
        if not clip:
            return "break"

        clip_norm = clip.replace("\r\n", "\n")
        start_line, start_col = map(int, self.text.index(start).split("."))
        end_line, end_col = map(int, self.text.index(end).split("."))
        orig_line = self.text.get(f"{start_line}.0", f"{start_line}.end")
        indent_match = re.match(r"^[ \t]+", orig_line)
        line_indent = indent_match.group(0) if indent_match else ""
        line_end_col = len(orig_line)

        is_single_full_line = (
          not force_exact
          and self._should_reconcile_single_line_indent()
          and start_line == end_line
          and start_col <= len(line_indent)
          and end_col >= line_end_col
          and "\n" not in clip_norm
      )
        if is_single_full_line:
            start = f"{start_line}.0"
            if clip_norm.startswith((" ", "\t")):
                clip = clip_norm
            elif line_indent:
                clip = line_indent + clip_norm.lstrip(" \t")
            else:
                clip = clip_norm
        elif not force_exact and self._should_preserve_paste_indent() and "\n" in clip_norm:
            orig_indents = []
            for ln in range(start_line, end_line + 1):
                txt = self.text.get(f"{ln}.0", f"{ln}.end")
                m = re.match(r"^[ \t]+", txt)
                if m:
                    orig_indents.append(m.group(0))
            base_indent = line_indent or (min(orig_indents, key=len) if orig_indents else "")
            if base_indent:
                has_trailing_nl = clip_norm.endswith("\n")
                parts = clip_norm.split("\n")
                if has_trailing_nl:
                    parts = parts[:-1]
                fixed = [parts[0]]
                for part in parts[1:]:
                    if part and not part.startswith((" ", "\t")):
                        fixed.append(base_indent + part)
                    else:
                        fixed.append(part)
                clip = "\n".join(fixed) + ("\n" if has_trailing_nl else "")

        self._last_search_match = None
        replaced_text = self.text.get(start, end)
        self.text.delete(start, end)
        insert_start = self.text.index(start)
        self.text.insert(insert_start, clip)
        insert_end = self.text.index(f"{insert_start}+{len(clip)}c")
        self.text.mark_set("_undo_start", insert_start)
        self.text.mark_gravity("_undo_start", tk.LEFT)
        self.text.mark_set("_undo_end", insert_end)
        self.text.mark_gravity("_undo_end", tk.RIGHT)
        self._last_output_undo = {
            "start": insert_start,
            "end": insert_end,
            "replaced_text": replaced_text,
            "inserted_text": clip,
        }
        self.text.mark_set("insert", insert_end)
        self.text.edit_separator()
        if used_sel:
            self.text.tag_remove("sel", "1.0", tk.END)
        self._clear_protected_highlight()
        self._on_content_changed()
        self._update_cursor_status()
        return "break"
