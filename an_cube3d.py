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
        win.title("Cube Core 2 - 6-Sided File Cube")
        win.geometry("480x520")
        win.configure(bg=self.skin["bg_main"])
        if self.always_on_top:
            win.attributes("-topmost", True)
        win.deiconify()
        win.lift()
        win.focus_force()

        bar = tk.Frame(win, bg=self.skin["bg_panel"], padx=8, pady=6)
        bar.pack(side=tk.TOP, fill=tk.X)
        tk.Button(
            bar,
            text="+ Add File / Program",
            command=self.prompt_add_cube_program,
            bg=self.skin["bg_input"],
            fg=self.skin["accent"],
            relief=tk.FLAT,
            padx=10,
            pady=3,
            font=self.ui_font_bold,
            cursor="hand2",
        ).pack(side=tk.LEFT)

        status_var = tk.StringVar(value="Drag to rotate · Click to open/launch · Right-click face")
        tk.Label(
            bar,
            textvariable=status_var,
            bg=self.skin["bg_panel"],
            fg=self.skin["muted_fg"],
            font=self.ui_font,
            anchor="e",
        ).pack(side=tk.RIGHT, padx=(8, 0))

        canvas = tk.Canvas(win, bg=self.skin["bg_main"], highlightthickness=0)
        canvas.pack(fill=tk.BOTH, expand=True)

        verts = [
            (-1, -1, -1), (1, -1, -1), (1, 1, -1), (-1, 1, -1),
            (-1, -1,  1), (1, -1,  1), (1, 1,  1), (-1, 1,  1),
        ]
        faces = self._cube3d_face_items()
        drawn_polys = []

        def _rot_x(theta):
            c, s = math.cos(theta), math.sin(theta)
            return [
                [1.0, 0.0, 0.0],
                [0.0, c, -s],
                [0.0, s, c],
            ]

        def _rot_y(theta):
            c, s = math.cos(theta), math.sin(theta)
            return [
                [c, 0.0, s],
                [0.0, 1.0, 0.0],
                [-s, 0.0, c],
            ]

        def _mat_mul(a, b):
            return [
                [
                    a[i][0] * b[0][j] + a[i][1] * b[1][j] + a[i][2] * b[2][j]
                    for j in range(3)
                ]
                for i in range(3)
            ]

        def _apply_rot(m, pt):
            x, y, z = pt
            return (
                m[0][0] * x + m[0][1] * y + m[0][2] * z,
                m[1][0] * x + m[1][1] * y + m[1][2] * z,
                m[2][0] * x + m[2][1] * y + m[2][2] * z,
            )

        init_rot = _mat_mul(_rot_x(0.55), _rot_y(0.75))
        state = {"rot": init_rot, "drag": None, "moved": False, "hover": False, "job": None}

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

        def on_motion(e):
            state["hover"] = True
            side, path = hit_face(e.x, e.y)
            if not side:
                status_var.set("Drag to rotate · Click to open/launch · Right-click face")
            elif path and os.path.exists(path):
                kind = "launch" if path.lower().endswith((".exe", ".bat", ".cmd", ".com", ".ps1")) else "doc"
                status_var.set(f"{side} ({kind}): {path}")
            else:
                status_var.set(f"{side}: empty (click + Add or right-click)")

        def on_leave(_e):
            state["hover"] = False
            if not state["drag"]:
                status_var.set("Drag to rotate · Click to open/launch · Right-click face")

        def on_press(e):
            state["drag"] = (e.x, e.y)
            state["moved"] = False

        def on_drag(e):
            if not state["drag"]:
                return
            dx, dy = e.x - state["drag"][0], e.y - state["drag"][1]
            if abs(dx) + abs(dy) > 3:
                state["moved"] = True
            delta = _mat_mul(_rot_x(dy * 0.012), _rot_y(dx * 0.012))
            state["rot"] = _mat_mul(delta, state["rot"])
            state["drag"] = (e.x, e.y)

        def on_release(e):
            was_click = state["drag"] is not None and not state["moved"]
            state["drag"] = None
            if not was_click:
                return
            _side, path = hit_face(e.x, e.y)
            if path and os.path.isfile(path):
                if path.lower().endswith((".exe", ".bat", ".cmd", ".com")):
                    os.startfile(path)
                else:
                    target_cube = "cube2" if os.path.basename(path).lower() != "readme.md" else "cube1"
                    if hasattr(self, "_switch_cube_indicator") and getattr(self, "_active_cube", "cube1") != target_cube:
                        self._switch_cube_indicator(target_cube)
                    self.load_file(path)

        def on_right_click(e):
            side, path = hit_face(e.x, e.y)
            if not side:
                return "break"
            menu = tk.Menu(win, tearoff=0)
            menu.add_command(label=f"Assign to {side}...", command=lambda s=side: self.prompt_add_cube_program(side=s))
            if path and os.path.exists(path):
                menu.add_command(
                    label="Open Folder",
                    command=lambda p=path: os.startfile(os.path.dirname(os.path.abspath(p))),
                )
                menu.add_command(label=f"Clear {side}", command=lambda s=side: self.clear_cube_side(s))
            try:
                menu.tk_popup(e.x_root, e.y_root)
            finally:
                menu.grab_release()
            return "break"

        canvas.bind("<Motion>", on_motion)
        canvas.bind("<Leave>", on_leave)
        canvas.bind("<ButtonPress-1>", on_press)
        canvas.bind("<B1-Motion>", on_drag)
        canvas.bind("<ButtonRelease-1>", on_release)
        canvas.bind("<Button-3>", on_right_click)

        def render():
            if not win.winfo_exists():
                return
            canvas.delete("all")
            drawn_polys.clear()
            w = max(1, canvas.winfo_width())
            h = max(1, canvas.winfo_height())
            cx, cy = w / 2, h / 2
            scale = min(w, h) * 0.24

            rot = [_apply_rot(state["rot"], v) for v in verts]

            projected = []
            for idxs, side, path, label, color in faces:
                pts3 = [rot[i] for i in idxs]
                avg_z = sum(p[2] for p in pts3) / 4.0
                pts2 = []
                for x, y, z in pts3:
                    fov = 4.2 / (4.2 - z)
                    pts2.append((cx + x * scale * fov, cy - y * scale * fov))
                projected.append((avg_z, pts2, side, path, label, color))

            projected.sort(key=lambda item: item[0])
            for _z, pts2, _side, path, label, color in projected:
                flat = [coord for pt in pts2 for coord in pt]
                poly_id = canvas.create_polygon(flat, fill=color, outline=self.skin["border"], width=2)
                drawn_polys.append((poly_id, _side, path))
                mx = sum(p[0] for p in pts2) / 4.0
                my = sum(p[1] for p in pts2) / 4.0
                canvas.create_text(mx, my, text=label, fill="#090b0f", font=self.ui_font_bold)

            if not state["drag"] and not state["hover"]:
                state["rot"] = _mat_mul(_rot_y(0.015), state["rot"])
            state["job"] = win.after(24, render)

        def on_close():
            if state["job"]:
                try:
                    win.after_cancel(state["job"])
                except Exception:
                    pass
            self._cube3d_win = None
            win.destroy()

        win.protocol("WM_DELETE_WINDOW", on_close)
        render()
