import os


class LockMixin:
    @staticmethod
    def _lock_key(path):
        return os.path.normcase(os.path.abspath(path))

    def _is_ephemeral_bundle_path(self, path):
        if not path:
            return False
        norm = self._lock_key(path)
        res_norm = self._lock_key(self.res_dir)
        app_norm = self._lock_key(self.app_dir)
        if res_norm != app_norm and (norm == res_norm or norm.startswith(res_norm + os.sep)):
            return True
        return "\\_mei" in norm

    def _sync_lock_state_for_current_file(self):
        if self.current_file:
            k = self._lock_key(self.current_file)
            # lock check
            self.file_locked = k in self.locked_files
        else:
            self.file_locked = bool(getattr(self, "_untitled_locked", False))
        self._refresh_lock_button_style()

    def _refresh_lock_button_style(self):
        s = self.skin
        if not hasattr(self, "lock_btn"):
            return
        if self.file_locked:
            self.lock_btn.configure(
                text="\U0001f512",
                bg=s["bg_panel"],
                fg=s["accent"],
                activebackground=s["bg_input"],
                activeforeground=s["title_fg"],
            )
        else:
            self.lock_btn.configure(
                text="\U0001f513",
                bg=s["bg_panel"],
                fg=s["muted_fg"],
                activebackground=s["bg_input"],
                activeforeground=s["accent"],
            )

    def toggle_file_lock(self):
        if self.current_file:
            key = self._lock_key(self.current_file)
            # lock toggled
            if key in self.locked_files:
                self.locked_files.remove(key)
                self.file_locked = False
            else:
                self.locked_files.add(key)
                self.file_locked = True
                if self.marked_lines:
                    self.locked_markers[key] = sorted(self.marked_lines)
            self._save_settings()
        else:
            self._untitled_locked = not self._untitled_locked
            self.file_locked = self._untitled_locked
        self._refresh_lock_button_style()
        self._update_title()
        pending = getattr(self, "_lock_search_job", None)
        if pending is not None:
            try:
                self.root.after_cancel(pending)
            except Exception:
                pass
            self._lock_search_job = None
        if hasattr(self, "top_hint"):
            msg = "Locked (premark only)" if self.file_locked else "Unlocked"
            self.top_hint.config(text=msg, fg=self.skin["muted_fg"])
            self.root.after(1600, lambda: self.top_hint.config(text="", fg=self.skin["muted_fg"]))
