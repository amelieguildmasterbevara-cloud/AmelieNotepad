import tkinter as tk


class SkinScrollbar(tk.Canvas):
    """Canvas-drawn scrollbar driven entirely by the active skin."""
    def __init__(self, master, orient, command=None, **kwargs):
        self.orient = orient
        self.command = command
        self.first = 0.0
        self.last = 1.0
        self.trough_color = "#0e1522"
        self.thumb_color = "#24546b"
        self.active_color = "#38e8ff"
        self.border_color = "#2ad4eb"
        self._drag_offset = None
        size = 14
        super().__init__(
            master,
            width=size if orient == tk.VERTICAL else 1,
            height=size if orient == tk.HORIZONTAL else 1,
            bg=self.trough_color,
            bd=0,
            highlightthickness=0,
            relief=tk.FLAT,
            **kwargs,
        )
        self.bind("<Configure>", self._draw)
        self.bind("<Button-1>", self._press)
        self.bind("<B1-Motion>", self._drag)
        self.bind("<ButtonRelease-1>", self._release)
        self.bind("<Enter>", self._enter)
        self.bind("<Leave>", self._leave)
        self._hover = False

    def configure_palette(self, trough, thumb, active, border):
        self.trough_color, self.thumb_color = trough, thumb
        self.active_color, self.border_color = active, border
        self.configure(bg=trough)
        self._draw()

    def set(self, first, last):
        try:
            self.first, self.last = float(first), float(last)
        except (TypeError, ValueError):
            self.first, self.last = 0.0, 1.0
        self._draw()

    def _geometry(self):
        length = self.winfo_height() if self.orient == tk.VERTICAL else self.winfo_width()
        cross = self.winfo_width() if self.orient == tk.VERTICAL else self.winfo_height()
        length = max(1, length)
        start = int(self.first * length)
        end = int(self.last * length)
        min_thumb = min(24, length)
        if end - start < min_thumb:
            end = min(length, start + min_thumb)
        start = max(0, min(start, max(0, length - min_thumb)))
        return length, cross, start, max(start + 1, end)

    def _draw(self, _event=None):
        if not self.winfo_exists():
            return
        self.delete("all")
        length, cross, start, end = self._geometry()
        pad = 2
        fill = self.active_color if self._hover else self.thumb_color
        if self.orient == tk.VERTICAL:
            self.create_rectangle(pad, start + 1, max(pad + 1, cross - pad), end - 1,
                                  fill=fill, outline=self.border_color, width=1)
        else:
            self.create_rectangle(start + 1, pad, end - 1, max(pad + 1, cross - pad),
                                  fill=fill, outline=self.border_color, width=1)

    def _position(self, event):
        return event.y if self.orient == tk.VERTICAL else event.x

    def _press(self, event):
        if self.winfo_toplevel().focus_displayof() is None:
            self._drag_offset = None
            return "break"
        length, _cross, start, end = self._geometry()
        pos = self._position(event)
        if start <= pos <= end:
            self._drag_offset = pos - start
        elif self.command:
            target = max(0.0, min(1.0, pos / max(1, length)))
            self.command("moveto", target)
            self._drag_offset = (end - start) // 2

    def _drag(self, event):
        if self.winfo_toplevel().focus_displayof() is None or self._drag_offset is None or not self.command:
            return "break"
        length, _cross, _start, end = self._geometry()
        thumb_len = max(1, end - _start)
        pos = self._position(event) - self._drag_offset
        fraction = max(0.0, min(1.0, pos / max(1, length - thumb_len)))
        self.command("moveto", fraction)

    def _release(self, _event):
        self._drag_offset = None

    def _enter(self, _event):
        self._hover = True
        self._draw()

    def _leave(self, _event):
        self._hover = False
        self._draw()
