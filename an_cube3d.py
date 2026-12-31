import os
import tkinter as tk


class Cube3DMixin:
    def _cube3d_face_items(self):
        faces = getattr(self, "_cube_face_files", None)
        if not isinstance(faces, dict):
            faces = {k: None for k in self.CUBE_FACE_ORDER}
            self._cube_face_files = faces
        if self.current_file and not faces.get("FRONT"):
            faces["FRONT"] = os.path.abspath(self.current_file)
        side_by_verts = {
            (0, 1, 2, 3): "BACK",
            (4, 5, 6, 7): "FRONT",
            (0, 4, 7, 3): "LEFT",
            (1, 5, 6, 2): "RIGHT",
            (3, 2, 6, 7): "TOP",
            (0, 1, 5, 4): "BOTTOM",
        }
        items = []
        for idxs, side in side_by_verts.items():
            path = faces.get(side)
            label = f"{side}: {os.path.basename(path)}" if path else f"{side} (+ Add)"
            items.append((idxs, side, path, label, self.CUBE_FACE_COLORS[side]))
        return items

    def refresh_cube2_3d_window(self):
        win = getattr(self, "_cube3d_win", None)
        if win is not None and win.winfo_exists() and hasattr(win, "_reload_faces"):
            win._reload_faces()

    def open_cube2_3d_window(self):
        import math

        if self._cube3d_win is not None and self._cube3d_win.winfo_exists():
            self._cube3d_win.lift()
            self._cube3d_win.focus_force()
            self.refresh_cube2_3d_window()
            return

        win = tk.Toplevel(self.root)
        self._cube3d_win = win
        win._cube3d_job = None
        win.title("Cube Core 2 - 6-Sided File Cube")

        transparent_key = "#010203"
        win.overrideredirect(True)
        win.configure(bg=transparent_key)
        try:
            win.wm_attributes("-transparentcolor", transparent_key)
        except tk.TclError:
            win.configure(bg=self.skin["bg_main"])

        try:
            parent_alpha = float(self.root.attributes("-alpha"))
            win.attributes("-alpha", max(0.2, min(1.0, parent_alpha)))
        except Exception:
            pass

        win.attributes("-topmost", True)
        win.deiconify()
        win.lift()

        def _monitor_bounds_win32():
            cur_sw = max(640, win.winfo_screenwidth())
            cur_sh = max(480, win.winfo_screenheight())
            if os.name != "nt":
                return 0, 0, cur_sw, cur_sh
            try:
                import ctypes
                from ctypes import wintypes

                user32 = ctypes.windll.user32

                class RECT(ctypes.Structure):
                    _fields_ = [
                        ("left", ctypes.c_long),
                        ("top", ctypes.c_long),
                        ("right", ctypes.c_long),
                        ("bottom", ctypes.c_long),
                    ]

                class MONITORINFO(ctypes.Structure):
                    _fields_ = [
                        ("cbSize", wintypes.DWORD),
                        ("rcMonitor", RECT),
                        ("rcWork", RECT),
                        ("dwFlags", wintypes.DWORD),
                    ]

                hwnd = user32.GetAncestor(win.winfo_id(), 2) or win.winfo_id()
                hmon = user32.MonitorFromWindow(hwnd, 2)
                info = MONITORINFO()
                info.cbSize = ctypes.sizeof(MONITORINFO)
                if hmon and user32.GetMonitorInfoW(hmon, ctypes.byref(info)):
                    r = info.rcMonitor
                    w = r.right - r.left
                    h = r.bottom - r.top
                    if w > 0 and h > 0:
                        return r.left, r.top, w, h

                sw = user32.GetSystemMetrics(0)
                sh = user32.GetSystemMetrics(1)
                if sw > 0 and sh > 0:
                    return 0, 0, sw, sh
            except Exception:
                pass
            return 0, 0, cur_sw, cur_sh

        def _apply_fullscreen_bounds():
            if not win.winfo_exists():
                return
            win.update_idletasks()
            mx, my, mw, mh = _monitor_bounds_win32()
            if os.name == "nt":
                try:
                    import ctypes
                    user32 = ctypes.windll.user32
                    try:
                        ctypes.windll.shcore.SetProcessDpiAwareness(2)
                    except Exception:
                        try:
                            user32.SetProcessDPIAware()
                        except Exception:
                            pass
                    user32.SetWindowPos.argtypes = [
                        ctypes.c_void_p,
                        ctypes.c_void_p,
                        ctypes.c_int,
                        ctypes.c_int,
                        ctypes.c_int,
                        ctypes.c_int,
                        ctypes.c_uint,
                    ]
                    user32.SetWindowPos.restype = ctypes.c_int
                    hwnd = user32.GetAncestor(win.winfo_id(), 2) or win.winfo_id()
                    HWND_TOPMOST = ctypes.c_void_p(-1)
                    SWP_NOACTIVATE = 0x0010
                    SWP_SHOWWINDOW = 0x0040
                    SWP_FRAMECHANGED = 0x0020
                    user32.SetWindowPos(
                        ctypes.c_void_p(hwnd),
                        HWND_TOPMOST,
                        int(mx),
                        int(my),
                        int(mw),
                        int(mh),
                        SWP_NOACTIVATE | SWP_SHOWWINDOW | SWP_FRAMECHANGED,
                    )
                except Exception:
                    win.geometry(f"{int(mw)}x{int(mh)}+{int(mx)}+{int(my)}")
            else:
                win.geometry(f"{int(mw)}x{int(mh)}+{int(mx)}+{int(my)}")
            win.attributes("-topmost", True)
            win.lift()

        canvas = tk.Canvas(win, bg=transparent_key, highlightthickness=0)
        canvas.pack(fill=tk.BOTH, expand=True)
        verts = [
            (-1, -1, -1), (1, -1, -1), (1, 1, -1), (-1, 1, -1),
            (-1, -1,  1), (1, -1,  1), (1, 1,  1), (-1, 1,  1),
        ]
        faces = self._cube3d_face_items()
        drawn_polys = []

        def _rot_x(theta):
            c, s = math.cos(theta), math.sin(theta)
            return [[1.0, 0.0, 0.0], [0.0, c, -s], [0.0, s, c]]

        def _rot_y(theta):
            c, s = math.cos(theta), math.sin(theta)
            return [[c, 0.0, s], [0.0, 1.0, 0.0], [-s, 0.0, c]]

        def _mat_mul(a, b):
            return [
                [sum(a[i][k] * b[k][j] for k in range(3)) for j in range(3)]
                for i in range(3)
            ]

        def _apply_rot(m, pt):
            x, y, z = pt
            return (
                m[0][0] * x + m[0][1] * y + m[0][2] * z,
                m[1][0] * x + m[1][1] * y + m[1][2] * z,
                m[2][0] * x + m[2][1] * y + m[2][2] * z,
            )

        face_rotations = {
            "FRONT": _mat_mul(_rot_x(0.0), _rot_y(0.0)),
            "RIGHT": _mat_mul(_rot_x(0.0), _rot_y(-math.pi / 2)),
            "BACK": _mat_mul(_rot_x(0.0), _rot_y(math.pi)),
            "LEFT": _mat_mul(_rot_x(0.0), _rot_y(math.pi / 2)),
            "TOP": _mat_mul(_rot_x(math.pi / 2), _rot_y(0.0)),
            "BOTTOM": _mat_mul(_rot_x(-math.pi / 2), _rot_y(0.0)),
        }
        face_order = ["FRONT", "RIGHT", "BACK", "LEFT", "TOP", "BOTTOM"]
        state = {"rot": face_rotations["FRONT"], "selected_idx": 0}

        def _reload_faces():
            faces[:] = self._cube3d_face_items()

        win._reload_faces = _reload_faces

        def hit_face(x, y):
            for poly_id, side, path in reversed(drawn_polys):
                coords = canvas.coords(poly_id)
                if len(coords) >= 8:
                    xs, ys = coords[0::2], coords[1::2]
                    if min(xs) <= x <= max(xs) and min(ys) <= y <= max(ys):
                        return side, path
            return None, None

        def _open_path(path):
            if not path or not os.path.isfile(path):
                return
            if path.lower().endswith((".exe", ".bat", ".cmd", ".com")):
                os.startfile(path)
            else:
                target_cube = "cube2" if os.path.basename(path).lower() != "readme.md" else "cube1"
                if hasattr(self, "_switch_cube_indicator") and getattr(self, "_active_cube", "cube1") != target_cube:
                    self._switch_cube_indicator(target_cube)
                self.load_file(path)

        def on_click(e):
            canvas.focus_set()
            _side, path = hit_face(e.x, e.y)
            _open_path(path)

        def _select_cube3d_face(side):
            if side in face_order:
                state["selected_idx"] = face_order.index(side)
                state["rot"] = face_rotations[side]

        horiz_loop = ["FRONT", "RIGHT", "BACK", "LEFT"]
        vert_loop = ["FRONT", "TOP", "BACK", "BOTTOM"]

        def _step_cube3d_horiz(delta):
            cur = face_order[state["selected_idx"]]
            nxt = horiz_loop[(horiz_loop.index(cur) + delta) % len(horiz_loop)] if cur in horiz_loop else ("RIGHT" if delta > 0 else "LEFT")
            _select_cube3d_face(nxt)

        def _step_cube3d_vert(delta):
            cur = face_order[state["selected_idx"]]
            nxt = vert_loop[(vert_loop.index(cur) + delta) % len(vert_loop)] if cur in vert_loop else ("TOP" if delta > 0 else "BOTTOM")
            _select_cube3d_face(nxt)

        def _open_selected_cube3d_side(_event=None):
            side = face_order[state["selected_idx"]]
            face_map = {item[1]: item[2] for item in faces}
            _open_path(face_map.get(side))
            return "break"

        def on_close(_event=None):
            job = getattr(win, "_cube3d_job", None)
            if job is not None:
                try:
                    win.after_cancel(job)
                except Exception:
                    pass
            win._cube3d_job = None
            self._cube3d_win = None
            win.destroy()
            return "break"

        canvas.configure(takefocus=True)
        canvas.focus_set()
        canvas.bind("<ButtonPress-1>", on_click)
        win.bind("<Left>", lambda _e: (_step_cube3d_horiz(-1), "break")[-1])
        win.bind("<Right>", lambda _e: (_step_cube3d_horiz(1), "break")[-1])
        win.bind("<Up>", lambda _e: (_step_cube3d_vert(1), "break")[-1])
        win.bind("<Down>", lambda _e: (_step_cube3d_vert(-1), "break")[-1])
        win.bind("<Return>", _open_selected_cube3d_side)
        win.bind("<F11>", lambda _e: (_apply_fullscreen_bounds(), "break")[-1])
        win.bind("<Escape>", on_close)
        win.bind("<End>", on_close)
        win.protocol("WM_DELETE_WINDOW", on_close)

        def render():
            if not win.winfo_exists():
                return
            canvas.delete("all")
            drawn_polys.clear()
            w = max(1, canvas.winfo_width())
            h = max(1, canvas.winfo_height())
            cx, cy = w / 2, h / 2
            scale_factor = 0.26
            base_scale = min(w, h) * scale_factor
            width_stretch = 1.35 if w >= h else 1.15
            scale_x = min(w * 0.28, base_scale * width_stretch)
            scale_y = min(h * 0.34, base_scale)

            rot = [_apply_rot(state["rot"], v) for v in verts]
            projected = []
            for idxs, side, path, label, color in faces:
                pts3 = [rot[i] for i in idxs]
                avg_z = sum(p[2] for p in pts3) / 4.0
                pts2 = []
                for x, y, z in pts3:
                    fov = 4.2 / (4.2 - z)
                    pts2.append((cx + x * scale_x * fov, cy - y * scale_y * fov))
                projected.append((avg_z, pts2, side, path, label, color))

            projected.sort(key=lambda item: item[0])
            for _z, pts2, _side, path, label, color in projected:
                flat = [coord for pt in pts2 for coord in pt]
                poly_id = canvas.create_polygon(flat, fill=color, outline="", width=0)
                drawn_polys.append((poly_id, _side, path))
                mx = sum(p[0] for p in pts2) / 4.0
                my = sum(p[1] for p in pts2) / 4.0
                canvas.create_text(mx, my, text=label, fill="#090b0f", font=self.ui_font_bold)

            win._cube3d_job = win.after(48, render)

        render()
        _apply_fullscreen_bounds()
        win.after(60, _apply_fullscreen_bounds)
        win.after(200, _apply_fullscreen_bounds)