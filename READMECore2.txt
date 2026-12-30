Switching C1 to C2 and back must bring you to where you left that core: the same file, cursor position, scroll position and protected highlight. Never remove or simplify working editor features unless I ask it includes smart behavior that every good notepad does and i think its behavior will carry over good to the cube. Each core is a frozen project i.e saving constantly to progress further with as little sync as possible: keep those calls in core switching, tab switching and file loading.
Test cube, tab and file loading changes, or say you could not. Cube highlighting must match the notepad, for example where a leftward selection starts.
The switch (routing and state): switching between C1 and C2 owns core routing, tab ownership, slot snapshots, and focus and window behavior. It must work cleanly without relying on visual lamps.
The lights (indicators and theme): lamps, button colors and core themes are a separate presentation layer. Treat them as their own concern.
Multifile mode: add a file and left click the switch to activate it. In multifile mode all active tabs work seamlessly, both visually and functionally. Right clicking removes a task they are bound to, to indicate which core they are operating under.
Ask me if unsure, and ask for any file you need instead of guessing its code. Give copy and paste blocks labeled Replace and With.
Keep mixins. Unique method names. Add needed imports. Return only changed methods, whole, and name their file.
Treat cube activation as one-way in the runtime modules, not a file state—never tie teardown or taskbar behavior to READMECore2.txt.

Files
AmelieNotepad.py: entry point (main), startup (__init__), core theme colors. Run and build this one.
an_common.py: app and resource folders, optional Pillow import, passing a file to an already running window
an_skins.py: theme data and constants (port, default theme, opacity steps)
an_scrollbar.py: SkinScrollbar, the themed scrollbar
an_ui.py: builds the window layout and widgets
an_window.py: icons, bear card, minimize and restore, focus, dragging, resizing
an_theme.py: applying themes, theme menu, opacity, always on top (pin)
an_settings.py: loading and saving settings, window geometry, fonts
an_files.py: open, save, save as, backups, restore opened version, window title
an_lock.py: lock for each file
an_events.py: event bindings, focus in and out, Escape
an_search.py: search bar, matches, go to line, pasting into search
an_editing.py: key handling, undo, status bar, scrolling
an_clipboard.py: copy, cut, paste, paste indentation
an_protected.py protected highlight, mouse selection, drag scrolling
an_markers.py: marked lines, gutter, jumping between marks, cube status
an_tabs.py: tab bar, switching, saving and closing tabs
an_cube.py: cube (multifile) state, cube indicators, adding programs to cube sides
an_cube3d.py: the 3D cube window
an_bear.py: bear image and animation, return to last click, cube 2 row, workspace right click
an_system.py: tray icon, closing the app, single instance server, save hint