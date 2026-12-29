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
