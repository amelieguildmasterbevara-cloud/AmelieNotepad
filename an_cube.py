import os
import datetime
import tkinter as tk
from tkinter import filedialog
from tkinter import messagebox
from an_skins import DEFAULT_SKIN, THEME_TAB_PALETTES


class CubeMixin:
    def _init_multifile_state(self):
        if not hasattr(self, "doc_tabs"):
            self.doc_tabs = []
            self.active_tab_idx = -1
            self.multi_file_mode = False
            self.tab_bar = None

    def _ensure_tab_bar(self):
        s = self.skin
        if getattr(self, "tab_bar", None) is not None and self.tab_bar.winfo_exists():
            self.tab_bar.configure(bg=s["bg_panel"])
            return
        self.tab_bar = tk.Frame(self.outer_frame, bg=s["bg_panel"], height=28)
        self.tab_bar.pack_propagate(False)

    def _cube_tab_paths(self, cube_name):
        owners = getattr(self, "_cube_owners", {})
        tab_paths = [t.get("path") for t in getattr(self, "doc_tabs", []) if t.get("path")]
        owned = set()
        for tab in getattr(self, "doc_tabs", []):
            p = tab.get("path")
            if not p:
                continue
            tab_cube = tab.get("cube") or owners.get(os.path.normcase(os.path.abspath(p)), "cube1")
            if tab_cube == cube_name:
                owned.add(p)
        if owned:
            return owned
        slot = self._cube_slots.get(cube_name, {})
        return {p for p in (slot.get("tabs") or []) if isinstance(p, str) and p}

    def _has_extra_cube_file(self):
        readme_names = {"readme.md", "readmeCore2.txt".lower()}
        for t in getattr(self, "doc_tabs", []):
            p = t.get("path")
            if p and os.path.basename(p).lower() not in readme_names:
                return True
        return False

    def _get_theme_tab_palette(self):
        skin_key = getattr(self, "current_skin_key", DEFAULT_SKIN)
        if skin_key in THEME_TAB_PALETTES:
            return THEME_TAB_PALETTES[skin_key]
        s = self.skin
        return {
            "active_bg": s["highlight_bg"],
            "active_fg": s["highlight_fg"],
            "active_border": s["accent"],
            "dim_bg": "#1b1c22",
            "dim_fg": "#7a7f90",
        }

    def _refresh_cube_indicator_styles(self):
        active_cube = getattr(self, "_active_cube", "cube1")
        palette = self._get_theme_tab_palette()
        has_extra = self._has_extra_cube_file()
        for cube_name, btn in (("cube1", getattr(self, "cube1_btn", None)), ("cube2", getattr(self, "cube2_btn", None))):
            if btn is None or not btn.winfo_exists():
                continue
            is_active = True if not has_extra else (cube_name == active_cube)
            active_bg = palette["active_bg"]
            active_fg = palette["active_fg"]
            idle_bg = palette["dim_bg"]
            idle_fg = palette["dim_fg"]
            btn.configure(
                bg=active_bg if is_active else idle_bg,
                fg=active_fg if is_active else idle_fg,
                activebackground=active_bg,
                activeforeground=active_fg,
                font=self.ui_font_bold if is_active else self.ui_font,
            )

    def _pulse_core_circuit(self, duration_ms=450):
        job = getattr(self, "_circuit_pulse_job", None)
        if job is not None:
            try:
                self.root.after_cancel(job)
            except Exception:
                pass
        self._circuit_pulse_on = True
        self._refresh_cube_indicator_styles()
        self._rebuild_tab_bar()

        def _settle():
            self._circuit_pulse_job = None
            self._circuit_pulse_on = False
            self._refresh_cube_indicator_styles()
            self._rebuild_tab_bar()

        self._circuit_pulse_job = self.root.after(duration_ms, _settle)

    def _cube_debug_log(self, event_name, extra=""):
        try:
            log_path = os.path.join(self.app_dir, "cube_switch_debug.log")
            doc_summary = [
                f"{i}:{os.path.basename(t.get('path') or '?')}@{t.get('cube')}"
                for i, t in enumerate(getattr(self, "doc_tabs", []))
            ]
            s1 = (self._cube_slots.get("cube1") or {}).get("tabs") or []
            s2 = (self._cube_slots.get("cube2") or {}).get("tabs") or []
            other_name = "cube2" if getattr(self, "_active_cube", "cube1") == "cube1" else "cube1"
            other_slot = self._cube_slots.get(other_name) or {}
            other_entries = other_slot.get("tab_entries") or []
            core_picked = getattr(self, "_cube_choice_confirmed", False)
            gate_state = getattr(self, "_last_open_gate_status", "idle")
            cube_state = getattr(self, "_cube_state", None)
            locked = getattr(self, "file_locked", False)
            s1_act = os.path.basename((self._cube_slots.get("cube1") or {}).get("active") or "") or "None"
            s2_act = os.path.basename((self._cube_slots.get("cube2") or {}).get("active") or "") or "None"
            readme_names = {"readme.md", "readmeCore2.txt".lower()}
            all_paths = [
                os.path.basename(t.get("path") or "").lower()
                for t in getattr(self, "doc_tabs", [])
                if t.get("path")
            ]
            extra_files = [p for p in all_paths if p not in readme_names]
            has_extra = bool(extra_files)
            active_cube = getattr(self, "_active_cube", "cube1")
            c1_lit = True if not has_extra else (active_cube == "cube1")
            c2_lit = True if not has_extra else (active_cube == "cube2")
            readme_pair_locked = not has_extra
            line = (
                f"{datetime.datetime.now().strftime('%H:%M:%S.%f')[:-3]} "
                f"[{event_name}] state={cube_state} active={active_cube} "
                f"picked={core_picked} gate={gate_state} locked={locked} "
                f"extra={has_extra} c1_lit={c1_lit} c2_lit={c2_lit} readme_lock={readme_pair_locked} "
                f"idx={getattr(self, 'active_tab_idx', -1)} "
                f"file={os.path.basename(self.current_file or '') or 'None'} "
                f"s1_act={s1_act} s2_act={s2_act} "
                f"tabs={doc_summary} s1={[os.path.basename(p) for p in s1]} "
                f"s2={[os.path.basename(p) for p in s2]} "
                f"other_entries={[os.path.basename(t.get('path') or '') for t in other_entries]}"
                f"{' | ' + extra if extra else ''}\n"
            )
            return
        except Exception:
            pass

    def _switch_cube_indicator(self, cube_name):
        if cube_name not in ("cube1", "cube2"):
            return
        self._cube_debug_log("ENTER", f"target={cube_name}")
        self._init_multifile_state()
        self._snapshot_current_tab()
        prev_order = []
        prev_seen = set()
        for t in list(getattr(self, "doc_tabs", [])):
            p = t.get("path")
            key = os.path.normcase(os.path.abspath(p)) if p else f"__untitled_{id(t)}"
            if key in prev_seen:
                continue
            prev_seen.add(key)
            prev_order.append(key)

        all_tabs = getattr(self, "_all_doc_tabs", {})
        owners = getattr(self, "_cube_owners", {})
        cur_prot = self.protected_range or self._get_active_protected_range()
        self._last_search_match = None
        cur_cube = getattr(self, "_active_cube", "cube1")
        for t in self.doc_tabs:
            p = t.get("path")
            norm_p = os.path.normcase(os.path.abspath(p)) if p else ""
            key = norm_p or f"__untitled_{id(t)}"
            pinned = owners.get(norm_p) or t.get("cube") or cur_cube
            if norm_p:
                owners[norm_p] = pinned
            all_tabs[key] = dict(
                t,
                cube=pinned,
                protected_range=t.get("protected_range"),
                marked_lines=set(t.get("marked_lines", ())),
                saved_lines=list(t.get("saved_lines", [])),
            )
        self._cube_owners = owners
        self._all_doc_tabs = all_tabs

        if 0 <= self.active_tab_idx < len(self.doc_tabs):
            self.doc_tabs[self.active_tab_idx]["protected_range"] = cur_prot
            cur_tab = self.doc_tabs[self.active_tab_idx]
            cur_key = os.path.normcase(os.path.abspath(cur_tab["path"])) if cur_tab.get("path") else f"__untitled_{id(cur_tab)}"
            if cur_key in all_tabs:
                all_tabs[cur_key]["protected_range"] = cur_prot

        self.protected_range = None
        self._last_protected_range = cur_prot
        self.text.tag_remove("protected_hl", "1.0", tk.END)
        self.text.tag_remove("protected_hl_blur", "1.0", tk.END)
        self.text.tag_remove("search_active", "1.0", tk.END)
        self.text.tag_remove("save_flash", "1.0", tk.END)
        self.text.tag_remove("sel", "1.0", tk.END)

        self._finish_cube_switch(cube_name, cur_cube, cur_prot, prev_order, all_tabs, owners)
        self.refresh_cube2_3d_window()

    def _is_cube_full(self):
        faces = getattr(self, "_cube_face_files", None)
        if not isinstance(faces, dict):
            return False
        return all(bool(faces.get(side)) for side in self.CUBE_FACE_ORDER)

    def add_program_to_cube(self, target_path, side=None, enforce_cap=False):
        if not target_path:
            return None
        abs_path = os.path.abspath(target_path)
        faces = getattr(self, "_cube_face_files", None)
        if not isinstance(faces, dict):
            faces = {k: None for k in self.CUBE_FACE_ORDER}
            self._cube_face_files = faces
        if side not in self.CUBE_FACE_ORDER:
            side = next((k for k in self.CUBE_FACE_ORDER if not faces.get(k)), None)
            if side is None:
                if enforce_cap:
                    return None
                side = "RIGHT"
        elif enforce_cap and faces.get(side) and faces.get(side) != abs_path:
            return None
        faces[side] = abs_path
        self._save_settings()
        self.refresh_cube2_3d_window()
        if hasattr(self, "_rebuild_tab_bar"):
            self._rebuild_tab_bar()
        return side

    def prompt_add_cube_program(self, side=None, enforce_cap=False):
        parent = self._cube3d_win if getattr(self, "_cube3d_win", None) and self._cube3d_win.winfo_exists() else self.root
        if enforce_cap:
            if side in self.CUBE_FACE_ORDER:
                faces = getattr(self, "_cube_face_files", {}) or {}
                if faces.get(side):
                    messagebox.showinfo("Cube Face Full", f"{side} is already assigned. Clear it first to replace.", parent=parent)
                    return
            elif self._is_cube_full():
                messagebox.showinfo("Cube Full", "All 6 C2 cube faces are already assigned. Clear a face first.", parent=parent)
                return
        path = filedialog.askopenfilename(
            parent=parent,
            title="Add File or Program to Cube Side",
            filetypes=[("All Files", "*.*"), ("Programs & Scripts", "*.exe *.py *.bat *.ps1 *.cmd")],
        )
        if path:
            self.add_program_to_cube(path, side=side, enforce_cap=enforce_cap)

    def put_file_in_cube_side(self, filepath, side=None):
        return self.add_program_to_cube(filepath, side=side)

    def clear_cube_side(self, side):
        faces = getattr(self, "_cube_face_files", None)
        if isinstance(faces, dict) and side in faces:
            faces[side] = None
            self._save_settings()
            self.refresh_cube2_3d_window()

    def _cube2_file_count(self):
        owners = getattr(self, "_cube_owners", {}) or {}
        paths = set()
        for tab in getattr(self, "doc_tabs", []):
            p = tab.get("path")
            if not p:
                continue
            norm = os.path.normcase(os.path.abspath(p))
            cube = tab.get("cube") or owners.get(norm) or "cube1"
            if cube == "cube2":
                paths.add(norm)
        slot_tabs = (self._cube_slots.get("cube2") or {}).get("tabs") or []
        for p in slot_tabs:
            if p:
                norm = os.path.normcase(os.path.abspath(p))
                if owners.get(norm, "cube2") == "cube2":
                    paths.add(norm)
        return len(paths)
    def _cube1_file_count(self):
        owners = getattr(self, "_cube_owners", {}) or {}
        paths = set()
        for tab in getattr(self, "doc_tabs", []):
            p = tab.get("path")
            if not p:
                continue
            norm = os.path.normcase(os.path.abspath(p))
            cube = tab.get("cube") or owners.get(norm) or "cube1"
            if cube == "cube1":
                paths.add(norm)
        slot_tabs = (self._cube_slots.get("cube1") or {}).get("tabs") or []
        for p in slot_tabs:
            if p:
                norm = os.path.normcase(os.path.abspath(p))
                if owners.get(norm, "cube1") == "cube1":
                    paths.add(norm)
        return len(paths)

    def _sync_cube2_file_to_3d(self, filepath):
        if not filepath:
            return None
        abs_path = os.path.abspath(filepath)
        norm_path = os.path.normcase(abs_path)
        faces = getattr(self, "_cube_face_files", None)
        if not isinstance(faces, dict):
            faces = {k: None for k in self.CUBE_FACE_ORDER}
            self._cube_face_files = faces

        for side in self.CUBE_FACE_ORDER:
            existing = faces.get(side)
            if existing and os.path.normcase(os.path.abspath(existing)) == norm_path:
                return side

        free_side = next((side for side in self.CUBE_FACE_ORDER if not faces.get(side)), None)
        if free_side is None:
            return None

        faces[free_side] = abs_path
        self._save_settings()
        self.refresh_cube2_3d_window()
        return free_side

    def init_fresh_readme_cube_faces(self, clear_saved=True):
        faces = {k: None for k in self.CUBE_FACE_ORDER}
        readme1 = self._find_asset(["README.md", "readme.md"])
        readme2 = self._find_asset(["READMECore2.txt", "ReadmeCore2.txt", "readmeCore2.txt"])
        if readme1 and os.path.isfile(readme1):
            faces["FRONT"] = os.path.abspath(readme1)
        if readme2 and os.path.isfile(readme2):
            second_side = "RIGHT" if "RIGHT" in faces else next(iter(faces), None)
            if second_side and not faces.get(second_side):
                faces[second_side] = os.path.abspath(readme2)
        self._cube_face_files = faces
        if clear_saved:
            if hasattr(self, "settings") and isinstance(self.settings, dict):
                self.settings["cube_face_files"] = {k: v for k, v in faces.items() if v}
            if hasattr(self, "_save_settings"):
                self._save_settings()
        self.refresh_cube2_3d_window()
        return faces

    def sync_cube_sides_from_tabs(self, max_sides=6):
        faces = getattr(self, "_cube_face_files", None)
        if not isinstance(faces, dict):
            return self.init_fresh_readme_cube_faces(clear_saved=False)
        readme = self._find_asset(["README.md", "readme.md"])
        if readme and not faces.get("FRONT"):
            faces["FRONT"] = os.path.abspath(readme)
        self.refresh_cube2_3d_window()
        return faces

    def _finish_cube_switch(self, cube_name, cur_cube, cur_prot, prev_order, all_tabs, owners):
        def _dedupe_entries(entries, target_cube):
            seen = {}
            ordered = []
            for t in entries:
                p = t.get("path")
                norm_p = os.path.normcase(os.path.abspath(p)) if p else ""
                key = norm_p or f"__untitled_{id(t)}"
                pinned_cube = (
                    owners.get(norm_p)
                    or all_tabs.get(key, {}).get("cube")
                    or t.get("cube")
                    or target_cube
                )
                entry = dict(
                    t,
                    cube=pinned_cube,
                    marked_lines=set(t.get("marked_lines", ())),
                    saved_lines=list(t.get("saved_lines", [])),
                )
                if key in seen:
                    ordered[seen[key]] = entry
                else:
                    seen[key] = len(ordered)
                    ordered.append(entry)
            return ordered

        for t in list(self.doc_tabs):
            p = t.get("path")
            if p and os.path.basename(p).lower() == "readme.md":
                k = os.path.normcase(os.path.abspath(p))
                all_tabs.setdefault(k, dict(t, cube=t.get("cube") or "cube1"))
        self._all_doc_tabs = all_tabs

        active_slot = self._cube_slots.setdefault(cur_cube, {})
        cur_ordered = [
            t for t in _dedupe_entries(list(self.doc_tabs), cur_cube)
            if (t.get("cube") or cur_cube) == cur_cube
        ]
        active_slot.update({
            "tabs": [t.get("path") for t in cur_ordered if t.get("path")],
            "tab_entries": cur_ordered,
            "active": self.current_file if (self.current_file and owners.get(os.path.normcase(os.path.abspath(self.current_file)), cur_cube) == cur_cube) else active_slot.get("active"),
            "protected": cur_prot,
            "yview": self.text.yview()[0],
            "insert": self.text.index("insert"),
            "spawned": True,
        })

        slot = self._cube_slots.setdefault(cube_name, {})
        slot["spawned"] = True
        self._active_cube = cube_name
        self._cube_choice_confirmed = True
        self._cube_state = "cube2_active" if cube_name == "cube2" else "cube1_multi"

        slot_entries = _dedupe_entries(slot.get("tab_entries") or [], cube_name)
        cube_all = _dedupe_entries(
            [t for t in all_tabs.values() if (t.get("cube") or "cube1") == cube_name],
            cube_name,
        )
        if cube_all:
            seen_keys = {
                (os.path.normcase(os.path.abspath(t["path"])) if t.get("path") else f"__untitled_{i}")
                for i, t in enumerate(slot_entries)
            }
            for t in cube_all:
                k = os.path.normcase(os.path.abspath(t["path"])) if t.get("path") else f"__untitled_{id(t)}"
                if k not in seen_keys:
                    slot_entries.append(t)
                    seen_keys.add(k)
        # Ensure README.md is never dropped from cube1's tab list
        if cube_name == "cube1":
            readme_entry = next(
                (
                    t for t in all_tabs.values()
                    if t.get("path") and os.path.basename(t["path"]).lower() == "readme.md"
                ),
                None,
            )
            if readme_entry:
                r_norm = os.path.normcase(os.path.abspath(readme_entry["path"]))
                if not any(
                    t.get("path") and os.path.normcase(os.path.abspath(t["path"])) == r_norm
                    for t in slot_entries
                ):
                    slot_entries.insert(0, dict(readme_entry, cube="cube1"))

        scoped_entries = [
            t for t in slot_entries
            if (t.get("cube") or cube_name) == cube_name
        ]
        deduped_scoped = []
        seen_norms = set()
        for t in scoped_entries:
            p = t.get("path")
            key = os.path.normcase(os.path.abspath(p)) if p else f"__untitled_{id(t)}"
            if key in seen_norms:
                continue
            seen_norms.add(key)
            deduped_scoped.append(t)
        scoped_entries = deduped_scoped

        if scoped_entries:
            self.doc_tabs = scoped_entries
            target_path = slot.get("active") or scoped_entries[0].get("path")
            target_norm = os.path.normcase(os.path.abspath(target_path)) if target_path else None
            match_idx = next(
                (
                    i for i, t in enumerate(self.doc_tabs)
                    if t.get("path") and os.path.normcase(os.path.abspath(t["path"])) == target_norm
                ),
                0,
            )
            self.active_tab_idx = -1
            target_path = slot.get("active") or scoped_entries[0].get("path")
            self._switch_to_tab(match_idx)
        else:
            if cube_name == "cube2" and not slot.get("readme_loaded") and not slot.get("tabs"):
                slot["readme_loaded"] = True
                readme_c2 = getattr(self, "_cube2_spec_path", None) or self._find_asset(
                    ["READMECore2.txt", "ReadmeCore2.txt", "readmeCore2.txt"]
                )
                if readme_c2 and os.path.isfile(readme_c2):
                    self.load_file(readme_c2)
                self._tab_highlight_on = True
                if hasattr(self, "_apply_core_theme_colors"):
                    self._apply_core_theme_colors()
                self._cube_debug_log("EXIT_C2_FALLBACK", f"target={cube_name}")
                self._rebuild_tab_bar()
                self.refresh_cube2_3d_window()
                return
            self.doc_tabs = []
            self.active_tab_idx = -1

        if 0 <= self.active_tab_idx < len(self.doc_tabs):
            cur_tab = self.doc_tabs[self.active_tab_idx]
            cur_tab["cube"] = cube_name
            cur_tab["core"] = self._core_for_path(cur_tab.get("path"), cube_name)
        self._sync_multifile_visibility()
        self._tab_highlight_on = True
        deduped_tabs = []
        seen_keys = set()
        seen_untitled = False
        for t in self.doc_tabs:
            p = t.get("path")
            if not p:
                if seen_untitled:
                    continue
                seen_untitled = True
                deduped_tabs.append(t)
                continue
            key = os.path.normcase(os.path.abspath(p))
            if key in seen_keys:
                continue
            seen_keys.add(key)
            deduped_tabs.append(t)

        other_cube = "cube2" if cube_name == "cube1" else "cube1"
        other_entries = (self._cube_slots.get(other_cube) or {}).get("tab_entries") or []
        for t in other_entries:
            p = t.get("path")
            if not p:
                continue
            key = os.path.normcase(os.path.abspath(p))
            if key in seen_keys:
                continue
            seen_keys.add(key)
            entry_copy = dict(t)
            entry_copy["cube"] = other_cube
            deduped_tabs.append(entry_copy)

        by_key = {}
        for t in deduped_tabs:
            p = t.get("path")
            key = os.path.normcase(os.path.abspath(p)) if p else f"__untitled_{id(t)}"
            by_key[key] = t

        merged_in_place = [by_key[k] for k in prev_order if k in by_key]
        placed = set(prev_order)
        for t in deduped_tabs:
            p = t.get("path")
            key = os.path.normcase(os.path.abspath(p)) if p else f"__untitled_{id(t)}"
            if key not in placed:
                placed.add(key)
                merged_in_place.append(t)

        self.doc_tabs = merged_in_place

        if self.current_file:
            cur_norm = os.path.normcase(os.path.abspath(self.current_file))
            matched = next(
                (
                    i for i, t in enumerate(self.doc_tabs)
                    if t.get("path") and os.path.normcase(os.path.abspath(t["path"])) == cur_norm
                ),
                None,
            )
            if matched is not None:
                self.active_tab_idx = matched

        if self.active_tab_idx >= len(self.doc_tabs):
            self.active_tab_idx = max(0, len(self.doc_tabs) - 1)

        if hasattr(self, "_apply_core_theme_colors"):
            self._apply_core_theme_colors()
        self._cube_debug_log("EXIT", f"target={cube_name}")
        self._rebuild_tab_bar()
        self.refresh_cube2_3d_window()
