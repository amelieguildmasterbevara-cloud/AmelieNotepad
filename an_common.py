import os
import sys
import socket
from an_skins import APP_PORT


def get_app_dir():
    if getattr(sys, "frozen", False):
        return os.path.dirname(os.path.abspath(sys.executable))
    return os.path.dirname(os.path.abspath(__file__))


try:
    from PIL import Image, ImageTk
    HAS_PIL = True
except ImportError:
    Image = None
    ImageTk = None
    HAS_PIL = False


def get_resource_dir():
    if getattr(sys, "frozen", False) and hasattr(sys, "_MEIPASS"):
        return sys._MEIPASS
    return os.path.dirname(os.path.abspath(__file__))


def forward_to_existing_instance(filepath):
    try:
        import ctypes
        ctypes.windll.user32.AllowSetForegroundWindow(0xFFFFFFFF)
    except Exception:
        pass
    try:
        with socket.create_connection(("127.0.0.1", APP_PORT), timeout=0.35) as sock:
            payload = filepath if filepath else "__FOCUS__"
            sock.sendall(payload.encode("utf-8"))
        return True
    except Exception:
        return False
SCRATCH_NOTES = {
    "cube1": {"filename": "README.md", "content": ""},
    "cube2": {"filename": "READMECore2.txt", "content": ""},
}


def get_scratch_note_filename(core_id="cube1"):
    entry = SCRATCH_NOTES.get(core_id, SCRATCH_NOTES["cube1"])
    return entry["filename"]


def get_scratch_note_path(core_id="cube1", base_dir=None):
    root_dir = base_dir or get_app_dir()
    return os.path.abspath(os.path.join(root_dir, get_scratch_note_filename(core_id)))


def ensure_scratch_note(core_id="cube1", base_dir=None, content=None):
    path = get_scratch_note_path(core_id=core_id, base_dir=base_dir)
    if content is None:
        content = SCRATCH_NOTES.get(core_id, SCRATCH_NOTES["cube1"])["content"]
    parent = os.path.dirname(path)
    try:
        os.makedirs(parent, exist_ok=True)
        if not os.path.exists(path):
            with open(path, "w", encoding="utf-8", newline="") as f:
                f.write(content)
        return path
    except Exception:
        return path